// Faux jeu pour les tests : rejoue des trames simulées sur le vrai protocole gRPC.
package main

import (
	"encoding/json"
	"net"
	"os"
	"strings"
	"time"

	"google.golang.org/grpc"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/metadata"
	"google.golang.org/grpc/status"
	"google.golang.org/protobuf/encoding/protojson"

	"telemetriepilote/telemetry"
)

type srv struct {
	telemetry.UnimplementedGameTelemetryServiceServer
	frames map[string][]json.RawMessage
}

func scn() string { b, _ := os.ReadFile("scn"); return strings.TrimSpace(string(b)) }

func (s srv) TelemetryStream(_ *telemetry.TelemetryStreamRequest, st grpc.ServerStreamingServer[telemetry.TelemetryStreamResponse]) error {
	md, _ := metadata.FromIncomingContext(st.Context())
	if a := md.Get("authorization"); len(a) != 1 || a[0] != "Bearer Bon-Code_42" {
		return status.Error(codes.Unauthenticated, "bad")
	}
	seq := uint64(time.Now().UnixMilli())
	cur, i := "", 0
	for {
		k := scn()
		if k != cur {
			cur, i = k, 0
		}
		f := &telemetry.TelemetryStreamResponse{Header: &telemetry.FrameHeader{}, Game: &telemetry.GameFrame{State: telemetry.GameState_GAME_STATE_FRONT_END}}
		if l := s.frames[k]; len(l) > 0 {
			if err := protojson.Unmarshal(l[i%len(l)], f); err != nil {
				panic(err)
			}
			i++
		}
		seq++
		f.Header.Sequence, f.Header.GameTimeUnixMs = seq, time.Now().UnixMilli()
		if err := st.Send(f); err != nil {
			return err
		}
		time.Sleep(50 * time.Millisecond)
	}
}

func main() {
	b, _ := os.ReadFile("frames.json")
	s := srv{}
	if err := json.Unmarshal(b, &s.frames); err != nil {
		panic(err)
	}
	l, err := net.Listen("tcp", os.Args[1])
	if err != nil {
		panic(err)
	}
	g := grpc.NewServer()
	telemetry.RegisterGameTelemetryServiceServer(g, s)
	g.Serve(l)
}
