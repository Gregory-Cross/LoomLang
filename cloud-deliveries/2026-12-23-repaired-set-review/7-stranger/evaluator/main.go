// An evaluator of Loom's edition 3, written from its page alone by a stranger to the reference evaluator.
package main

import (
	"fmt"
	"io"
	"os"
	"runtime/debug"
	"strconv"
)

func main() {
	defer func() {
		if x := recover(); x != nil {
			if r, ok := x.(refusal); ok {
				fmt.Fprintln(os.Stderr, r.msg)
				os.Exit(2)
			}
			panic(x)
		}
	}()
	debug.SetMaxStack(4 << 30)
	if len(os.Args) != 5 || os.Args[3] != "program-stdin" || (os.Args[2] != "ordinary" && os.Args[2] != "linked-exact") {
		refuse("call: PROGRAM KEY ordinary|linked-exact program-stdin BYTES")
	}
	want, err := strconv.Atoi(os.Args[4])
	if err != nil || want < 0 || want > 8000000 || strconv.Itoa(want) != os.Args[4] {
		refuse("the number of bytes is no canonical numeral up to 8000000")
	}
	b, _ := io.ReadAll(io.LimitReader(os.Stdin, int64(want)+1))
	if len(b) != want {
		refuse("the input doesn't have the number of bytes that was promised")
	}
	observer := os.Args[2]
	d := decode(readAll(b))
	gs := d.grounds(observer == "linked-exact")
	if len(gs) == 1 {
		g := gs[0]
		r := M{"category": g.category, "cause": g.cause, "detail": g.cause, "phase": "pre-entry", "locus": g.locus, "subject": M{"kind": "program", "program": d.ctx.get("program").s}}
		o := M{"batch": d.batch, "start": d.start, "observer": observer, "kind": "pre-entry", "report": merge(r, g.extra)}
		fmt.Print(line(o))
		return
	}
	d.screen()
	fmt.Print(d.run(observer))
}
