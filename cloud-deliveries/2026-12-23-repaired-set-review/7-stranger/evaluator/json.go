package main

// The reader of PROGRAM-INPUT.md: strict JSON subset with byte positions, and the canonical writer.

import (
	"fmt"
	"math/big"
	"sort"
	"strings"
)

type J struct { // a value as read; objects keep the written order
	k    byte // 'o' 'a' 's' 'n' '0'
	keys []string
	vals []*J
	s    string
	n    *big.Int
}

func (j *J) get(k string) *J {
	for i, x := range j.keys {
		if x == k {
			return j.vals[i]
		}
	}
	return nil
}

type refusal struct{ msg string }

func refuse(f string, a ...any) { panic(refusal{fmt.Sprintf(f, a...)}) }

type reader struct {
	b     []byte
	i     int
	depth int
}

func (r *reader) bad(at int, why string) { refuse("the text can't be read: %s at byte %d", why, at) }

func (r *reader) space() {
	for r.i < len(r.b) && (r.b[r.i] == ' ' || r.b[r.i] == '\t' || r.b[r.i] == '\n' || r.b[r.i] == '\r') {
		r.i++
	}
}

func (r *reader) peek(what string) byte {
	r.space()
	if r.i >= len(r.b) {
		r.bad(len(r.b), "the input ends before "+what)
	}
	return r.b[r.i]
}

// str reads a string and calls atClose with its content while standing on the closing quote.
func (r *reader) str(atClose func(string)) string {
	r.i++
	from := r.i
	for {
		if r.i >= len(r.b) {
			r.bad(len(r.b), "the input ends inside a string")
		}
		c := r.b[r.i]
		switch {
		case c == '"':
			s := string(r.b[from:r.i])
			if atClose != nil {
				atClose(s)
			}
			r.i++
			return s
		case c < 0x20:
			r.bad(r.i, "a control byte in a string")
		case c == '\\':
			r.bad(r.i, "an escape in a string")
		case c < 0x80:
			r.i++
		default:
			n, lo, hi := 0, byte(0x80), byte(0xbf)
			switch {
			case c >= 0xc2 && c <= 0xdf:
				n = 1
			case c >= 0xe0 && c <= 0xef:
				n = 2
				if c == 0xe0 {
					lo = 0xa0
				}
				if c == 0xed {
					hi = 0x9f
				}
			case c >= 0xf0 && c <= 0xf4:
				n = 3
				if c == 0xf0 {
					lo = 0x90
				}
				if c == 0xf4 {
					hi = 0x8f
				}
			default:
				r.bad(r.i, "a byte that starts no UTF-8 character")
			}
			r.i++
			for ; n > 0; n-- {
				if r.i >= len(r.b) {
					r.bad(len(r.b), "the input ends inside a character")
				}
				if r.b[r.i] < lo || r.b[r.i] > hi {
					r.bad(r.i, "a byte that can't continue a UTF-8 character")
				}
				lo, hi = 0x80, 0xbf
				r.i++
			}
		}
	}
}

func (r *reader) open() {
	if r.depth == 64 {
		r.bad(r.i, "a list or object inside 64 open ones")
	}
	r.depth++
	r.i++
}

func (r *reader) value() *J {
	c := r.peek("a value")
	switch {
	case c == '{':
		r.open()
		o := &J{k: 'o'}
		seen := map[string]bool{}
		if r.peek("a member or }") == '}' {
			r.i++
			r.depth--
			return o
		}
		for {
			if r.peek("a member name") != '"' {
				r.bad(r.i, "a member name is needed")
			}
			key := r.str(func(s string) {
				if seen[s] {
					r.bad(r.i, "a member name for the second time")
				}
			})
			seen[key] = true
			if r.peek("a colon") != ':' {
				r.bad(r.i, "a colon is needed")
			}
			r.i++
			o.keys = append(o.keys, key)
			o.vals = append(o.vals, r.value())
			c := r.peek("a comma or }")
			if c == '}' {
				r.i++
				r.depth--
				return o
			}
			if c != ',' {
				r.bad(r.i, "a comma or } is needed")
			}
			r.i++
		}
	case c == '[':
		r.open()
		a := &J{k: 'a'}
		if r.peek("a value or ]") == ']' {
			r.i++
			r.depth--
			return a
		}
		for {
			a.vals = append(a.vals, r.value())
			c := r.peek("a comma or ]")
			if c == ']' {
				r.i++
				r.depth--
				return a
			}
			if c != ',' {
				r.bad(r.i, "a comma or ] is needed")
			}
			r.i++
		}
	case c == '"':
		return &J{k: 's', s: r.str(nil)}
	case c >= '0' && c <= '9':
		from := r.i
		r.i++
		for r.i < len(r.b) && r.b[r.i] >= '0' && r.b[r.i] <= '9' {
			if c == '0' {
				r.bad(r.i, "a digit after a leading zero")
			}
			r.i++
		}
		n, _ := new(big.Int).SetString(string(r.b[from:r.i]), 10)
		return &J{k: 'n', n: n}
	case c == 'n':
		for k := 0; k < 4; k++ {
			if r.i >= len(r.b) {
				r.bad(len(r.b), "the input ends inside null")
			}
			if r.b[r.i] != "null"[k] {
				r.bad(r.i, "null is misspelt")
			}
			r.i++
		}
		return &J{k: '0'}
	}
	r.bad(r.i, "no value starts so")
	return nil
}

func readAll(b []byte) *J {
	r := &reader{b: b}
	v := r.value()
	r.space()
	if r.i < len(b) {
		r.bad(r.i, "something follows the document")
	}
	return v
}

// ---- writer: keys in byte order, no spaces, natural numbers in decimal

type M map[string]any
type L []any

func write(sb *strings.Builder, v any) {
	switch x := v.(type) {
	case nil:
		sb.WriteString("null")
	case bool:
		fmt.Fprint(sb, x)
	case int:
		fmt.Fprint(sb, x)
	case *big.Int:
		sb.WriteString(x.String())
	case string:
		sb.WriteByte('"')
		sb.WriteString(strings.NewReplacer(`\`, `\\`, `"`, `\"`).Replace(x))
		sb.WriteByte('"')
	case Pair:
		write(sb, L{x.w, x.c})
	case L:
		sb.WriteByte('[')
		for i, e := range x {
			if i > 0 {
				sb.WriteByte(',')
			}
			write(sb, e)
		}
		sb.WriteByte(']')
	case M:
		ks := make([]string, 0, len(x))
		for k := range x {
			ks = append(ks, k)
		}
		sort.Strings(ks)
		sb.WriteByte('{')
		for i, k := range ks {
			if i > 0 {
				sb.WriteByte(',')
			}
			write(sb, k)
			sb.WriteByte(':')
			write(sb, x[k])
		}
		sb.WriteByte('}')
	default:
		panic(fmt.Sprintf("writer: %T", v))
	}
}

func line(v any) string {
	var sb strings.Builder
	write(&sb, v)
	return sb.String() + "\n"
}
