// SecondVisor : lit la télémétrie officielle de Star Citizen sur ce PC et l'affiche dans une fenêtre.
// Lecture seule : le programme n'appelle que TelemetryStream et n'envoie jamais d'action au jeu.
package main

import (
	"context"
	"embed"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"log"
	"net"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"time"

	"google.golang.org/grpc"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/credentials/insecure"
	"google.golang.org/grpc/metadata"
	"google.golang.org/grpc/status"
	"google.golang.org/protobuf/encoding/protojson"

	"secondvisor/telemetry"
)

const version = "1.3.2"

//go:embed all:ecran
var embedded embed.FS

var (
	gameAddr = env("SV_JEU", "127.0.0.1:2942")
	webAddr  = env("SV_ECRAN", "127.0.0.1:47811")
)

func env(k, d string) string {
	if v := os.Getenv(k); v != "" {
		return v
	}
	return d
}

type hub struct {
	mu      sync.Mutex
	clients map[chan string]bool
	frame   string
	state   string
	left    time.Time
	wake    chan struct{}
	pass    string
}

func event(name, data string) string { return "event: " + name + "\ndata: " + data + "\n\n" }

func (h *hub) send(msg string) { // h.mu déjà pris
	for c := range h.clients {
		select {
		case c <- msg:
		default: // écran en retard : cette trame est sautée
		}
	}
}

func (h *hub) setState(s string) {
	h.mu.Lock()
	defer h.mu.Unlock()
	if h.state != s {
		h.state = s
		log.Println("état :", s)
		h.send(event("etat", s))
	}
}

func (h *hub) setFrame(s string) {
	h.mu.Lock()
	defer h.mu.Unlock()
	h.frame = s
	h.send(event("trame", s))
}

func (h *hub) password() string { h.mu.Lock(); defer h.mu.Unlock(); return h.pass }

// Le jeu n'envoie le détail de la quête qu'une fois par révision : on le remet sur les trames suivantes
// de la même révision, pour un écran ouvert en cours de route.
type contractCache struct {
	rev     uint32
	details *telemetry.ContractDetails
}

func (c *contractCache) fill(f *telemetry.TelemetryStreamResponse) {
	t := f.GetActor().GetState().GetTrackedContract()
	if t == nil {
		c.details = nil
		return
	}
	if t.Details != nil {
		c.rev, c.details = t.Revision, t.Details
	} else if c.details != nil && c.rev == t.Revision {
		t.Details = c.details
	}
}

var toJSON = protojson.MarshalOptions{UseProtoNames: true, EmitDefaultValues: true}

func (h *hub) stream(pass string) error {
	conn, err := grpc.NewClient(gameAddr, grpc.WithTransportCredentials(insecure.NewCredentials()), grpc.WithNoProxy())
	if err != nil {
		return err
	}
	defer conn.Close()
	ctx, cancel := context.WithCancel(metadata.AppendToOutgoingContext(context.Background(), "authorization", "Bearer "+pass))
	defer cancel()
	st, err := telemetry.NewGameTelemetryServiceClient(conn).TelemetryStream(ctx, &telemetry.TelemetryStreamRequest{})
	if err != nil {
		return err
	}
	// Coupe le flux si le jeu ne répond plus, ou si le code change.
	alive := make(chan struct{}, 1)
	go func() {
		t := time.NewTimer(10 * time.Second)
		for {
			select {
			case <-alive:
				t.Reset(10 * time.Second)
			case <-t.C:
				cancel()
				return
			case <-ctx.Done():
				return
			}
		}
	}()
	var quest contractCache
	for {
		f, err := st.Recv()
		if err != nil {
			return err
		}
		select {
		case alive <- struct{}{}:
		default:
		}
		if h.password() != pass {
			return nil
		}
		h.setState("connecte")
		quest.fill(f)
		b, err := toJSON.Marshal(f)
		if err != nil {
			log.Println("trame illisible :", err)
			continue
		}
		h.setFrame(string(b))
	}
}

func (h *hub) run() {
	for {
		pass := h.password()
		if pass == "" {
			h.setState("sans_code")
			<-h.wake
			continue
		}
		err := h.stream(pass)
		if h.password() != pass {
			continue
		}
		log.Println("flux terminé :", status.Code(err))
		wait := 3 * time.Second
		switch status.Code(err) {
		case codes.Unauthenticated: // ne pas insister avec un mauvais code
			h.setState("code_refuse")
			<-h.wake
			continue
		default:
			h.setState("jeu_absent")
		}
		select {
		case <-h.wake:
		case <-time.After(wait):
		}
	}
}

func validPass(p string) bool {
	if p == "" || len(p) > 128 || p != strings.TrimSpace(p) {
		return false
	}
	for _, c := range p {
		if c < 32 || c > 126 {
			return false
		}
	}
	return true
}

// Seule la page servie par ce programme peut lui parler.
func guard(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		o := r.Header.Get("Origin")
		site := r.Header.Get("Sec-Fetch-Site")
		if r.Host != webAddr || (o != "" && o != "http://"+webAddr) || site == "cross-site" || site == "same-site" {
			http.Error(w, "refusé", http.StatusForbidden)
			return
		}
		w.Header().Set("Cache-Control", "no-store")
		w.Header().Set("X-Content-Type-Options", "nosniff")
		w.Header().Set("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'")
		next.ServeHTTP(w, r)
	})
}

func screenDir() (fs.FS, string) { // le dossier « ecran » à côté du programme passe avant la copie intégrée
	if exe, err := os.Executable(); err == nil {
		d := filepath.Join(filepath.Dir(exe), "ecran")
		if _, err := os.Stat(filepath.Join(d, "index.html")); err == nil {
			return os.DirFS(d), filepath.Join(d, "index.html")
		}
	}
	sub, _ := fs.Sub(embedded, "ecran")
	return sub, ""
}

func (h *hub) watch(file string) { // recharge l'écran quand il est mis à jour
	var old time.Time
	for ; file != ""; time.Sleep(3 * time.Second) {
		s, err := os.Stat(file)
		if err != nil {
			continue
		}
		if !old.IsZero() && !s.ModTime().Equal(old) {
			h.mu.Lock()
			h.send(event("recharger", "1"))
			h.mu.Unlock()
		}
		old = s.ModTime()
	}
}

func (h *hub) routes(screen fs.FS) http.Handler {
	m := http.NewServeMux()
	m.Handle("GET /", http.FileServerFS(screen))
	m.HandleFunc("GET /version", func(w http.ResponseWriter, r *http.Request) { fmt.Fprint(w, "secondvisor "+version) })
	m.HandleFunc("GET /flux", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "text/event-stream")
		rc := http.NewResponseController(w)
		c := make(chan string, 8)
		h.mu.Lock()
		h.clients[c] = true
		first := event("etat", h.state)
		if h.state == "connecte" && h.frame != "" {
			first += event("trame", h.frame)
		}
		h.mu.Unlock()
		defer func() { h.mu.Lock(); delete(h.clients, c); h.left = time.Now(); h.mu.Unlock() }()
		io.WriteString(w, first)
		rc.Flush()
		ping := time.NewTicker(10 * time.Second)
		defer ping.Stop()
		for {
			var s string
			select {
			case <-r.Context().Done():
				return
			case s = <-c:
			case <-ping.C:
				s = ": ok\n\n"
			}
			if _, err := io.WriteString(w, s); err != nil {
				return
			}
			rc.Flush()
		}
	})
	m.HandleFunc("POST /code", func(w http.ResponseWriter, r *http.Request) {
		var b struct{ Code string }
		if json.NewDecoder(http.MaxBytesReader(w, r.Body, 4096)).Decode(&b) != nil || (b.Code != "" && !validPass(b.Code)) {
			http.Error(w, "code invalide", http.StatusBadRequest)
			return
		}
		if err := savePass(b.Code); err != nil {
			log.Println("code non enregistré :", err)
		}
		h.mu.Lock()
		h.pass = b.Code
		h.mu.Unlock()
		h.setState("connexion")
		select {
		case h.wake <- struct{}{}:
		default:
		}
	})
	m.HandleFunc("POST /quitter", func(w http.ResponseWriter, r *http.Request) {
		go func() { time.Sleep(300 * time.Millisecond); os.Exit(0) }()
	})
	return guard(m)
}

func dataDir() string {
	d := os.Getenv("SV_DONNEES")
	if d == "" {
		c, err := os.UserCacheDir() // %LocalAppData%
		if err != nil {
			c = os.TempDir()
		}
		d = filepath.Join(c, "SecondVisor")
	}
	os.MkdirAll(d, 0o700)
	return d
}

// Le programme s'appelait « Télémétrie pilote » jusqu'à la version 1.3.0 : on reprend le code du jeu enregistré
// sous l'ancien nom, puis on retire l'ancien dossier.
func migrate() {
	c, err := os.UserCacheDir()
	if err != nil || os.Getenv("SV_DONNEES") != "" {
		return
	}
	old := filepath.Join(c, "TelemetriePilote")
	if _, err := os.Stat(old); err != nil {
		return
	}
	if _, err := os.Stat(passFile()); errors.Is(err, fs.ErrNotExist) {
		if err := os.Rename(filepath.Join(old, "code.bin"), passFile()); err != nil && !errors.Is(err, fs.ErrNotExist) {
			log.Println("ancien code non repris :", err)
			return
		}
	}
	os.Remove(filepath.Join(old, "code.bin"))
	os.Remove(filepath.Join(old, "journal.txt"))
	os.Remove(old) // sans effet s'il contient autre chose
}

// running donne le nom et la version du programme qui occupe déjà l'adresse, s'il répond.
func running(url string) string {
	c := http.Client{Timeout: 2 * time.Second}
	r, err := c.Get(url + "version")
	if err != nil {
		return ""
	}
	defer r.Body.Close()
	b, _ := io.ReadAll(io.LimitReader(r.Body, 100))
	return string(b)
}

// replaceOld arrête une version encore ouverte sous l'ancien nom et prend sa place.
func replaceOld(url string) (net.Listener, error) {
	c := http.Client{Timeout: 2 * time.Second}
	if r, err := c.Post(url+"quitter", "", nil); err == nil {
		r.Body.Close()
	}
	for i := 0; ; i++ {
		time.Sleep(250 * time.Millisecond)
		l, err := net.Listen("tcp", webAddr)
		if err == nil || i == 20 {
			return l, err
		}
	}
}

func passFile() string { return filepath.Join(dataDir(), "code.bin") }

func savePass(p string) error {
	if p == "" {
		err := os.Remove(passFile())
		if errors.Is(err, fs.ErrNotExist) {
			return nil
		}
		return err
	}
	b, err := protect([]byte(p))
	if err != nil {
		return err
	}
	return os.WriteFile(passFile(), b, 0o600)
}

func loadPass() string {
	b, err := os.ReadFile(passFile())
	if err != nil {
		return ""
	}
	p, err := unprotect(b)
	if err != nil || !validPass(string(p)) {
		return ""
	}
	return string(p)
}

func main() {
	if f, err := os.Create(filepath.Join(dataDir(), "journal.txt")); err == nil {
		log.SetOutput(f)
	}
	log.Println("SecondVisor", version)
	url := "http://" + webAddr + "/"
	l, err := net.Listen("tcp", webAddr)
	if err != nil {
		switch v := running(url); {
		case strings.HasPrefix(v, "secondvisor"): // déjà lancé : on rouvre seulement la fenêtre
			openWindow(url)
			return
		case strings.HasPrefix(v, "telemetrie-pilote"):
			l, err = replaceOld(url)
		}
	}
	if err != nil {
		log.Println(err)
		alert(message("Le port "+webAddr+" est déjà utilisé par un autre programme.", "Port "+webAddr+" is already used by another program."))
		return
	}
	migrate()
	h := &hub{clients: map[chan string]bool{}, state: "connexion", wake: make(chan struct{}, 1), pass: loadPass(), left: time.Now()}
	screen, file := screenDir()
	go h.run()
	go h.watch(file)
	go func() { // s'arrête tout seul 5 minutes après la fermeture de la fenêtre
		for range time.Tick(10 * time.Second) {
			h.mu.Lock()
			stop := len(h.clients) == 0 && time.Since(h.left) > 5*time.Minute
			h.mu.Unlock()
			if stop {
				os.Exit(0)
			}
		}
	}()
	openWindow(url)
	log.Fatal((&http.Server{Handler: h.routes(screen), ReadHeaderTimeout: 5 * time.Second}).Serve(l))
}
