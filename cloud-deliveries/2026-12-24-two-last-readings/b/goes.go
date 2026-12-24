// A Go program that reads its start and then dies in the way its environment names. Real Go, no imitation of its words.
package main

import (
	"io"
	"os"
	"os/signal"
	"syscall"
	"time"
)

func deep(n int) int { return deep(n+1) + n }
func main() {
	io.Copy(io.Discard, os.Stdin)
	switch os.Getenv("DIE") {
	case "stack":
		println(deep(0))
	case "deadlock":
		select {}
	case "map":
		m := map[int]int{}
		for i := 0; i < 8; i++ {
			go func() {
				for {
					m[1]++
				}
			}()
		}
		time.Sleep(20 * time.Second)
	case "quit":
		signal.Reset()
		syscall.Kill(os.Getpid(), syscall.SIGQUIT)
		time.Sleep(5 * time.Second)
	}
}
