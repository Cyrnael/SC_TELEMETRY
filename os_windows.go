package main

import (
	"log"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"unsafe"

	"golang.org/x/sys/windows"
)

func blob(b []byte) *windows.DataBlob {
	if len(b) == 0 {
		return &windows.DataBlob{}
	}
	return &windows.DataBlob{Size: uint32(len(b)), Data: &b[0]}
}

func take(o windows.DataBlob) []byte {
	defer windows.LocalFree(windows.Handle(unsafe.Pointer(o.Data)))
	return append([]byte(nil), unsafe.Slice(o.Data, o.Size)...)
}

// Le code est chiffré par Windows pour ce compte utilisateur.
func protect(b []byte) ([]byte, error) {
	var o windows.DataBlob
	if err := windows.CryptProtectData(blob(b), nil, nil, 0, nil, windows.CRYPTPROTECT_UI_FORBIDDEN, &o); err != nil {
		return nil, err
	}
	return take(o), nil
}

func unprotect(b []byte) ([]byte, error) {
	var o windows.DataBlob
	if err := windows.CryptUnprotectData(blob(b), nil, nil, 0, nil, windows.CRYPTPROTECT_UI_FORBIDDEN, &o); err != nil {
		return nil, err
	}
	return take(o), nil
}

// L'option de lecture automatique laisse la voix « alerte missile » parler sans clic préalable.
// Edge l'ignore s'il est déjà ouvert : l'écran propose alors un bouton.
func openWindow(url string) {
	if os.Getenv("TP_SANS_FENETRE") != "" {
		return
	}
	for _, v := range []string{"ProgramFiles(x86)", "ProgramFiles"} {
		edge := filepath.Join(os.Getenv(v), `Microsoft\Edge\Application\msedge.exe`)
		if _, err := os.Stat(edge); err == nil {
			if err := exec.Command(edge, "--app="+url, "--autoplay-policy=no-user-gesture-required").Start(); err == nil {
				return
			}
		}
	}
	u, _ := windows.UTF16PtrFromString(url)
	op, _ := windows.UTF16PtrFromString("open")
	if err := windows.ShellExecute(0, op, u, nil, nil, windows.SW_SHOWNORMAL); err != nil {
		log.Println("fenêtre :", err)
		alert(message("Ouvre cette adresse dans ton navigateur : "+url, "Open this address in your browser: "+url))
	}
}

// Ces messages s'affichent sans la page, donc sans son réglage de langue : ils suivent la langue de Windows.
func message(fr, en string) string {
	l, err := windows.GetUserPreferredUILanguages(windows.MUI_LANGUAGE_NAME)
	if err != nil || len(l) == 0 || strings.HasPrefix(strings.ToLower(l[0]), "fr") {
		return fr
	}
	return en
}

func alert(s string) {
	t, _ := windows.UTF16PtrFromString(s)
	c, _ := windows.UTF16PtrFromString("Télémétrie pilote")
	windows.MessageBox(0, t, c, windows.MB_OK|windows.MB_ICONINFORMATION)
}
