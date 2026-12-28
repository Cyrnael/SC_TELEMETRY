//go:build !windows

package main

import "log"

// Version de développement : sert uniquement aux tests.
func protect(b []byte) ([]byte, error)   { return b, nil }
func unprotect(b []byte) ([]byte, error) { return b, nil }
func openWindow(url string)              { log.Println("ouvrir", url) }
func alert(s string)                     { log.Println(s) }
func message(fr, _ string) string        { return fr }
