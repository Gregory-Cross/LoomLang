package main

// The run: one event for each priced site, one structural line for each let, analysis and rule choice.

import (
	"math/big"
	"strings"
)

type Pair struct{ w, c any } // *big.Int, or nil for an unknown number

func num(n int) *big.Int           { return big.NewInt(int64(n)) }
func pair(w, c *big.Int) Pair      { return Pair{w, c} }
func plus(a, b *big.Int) *big.Int  { return new(big.Int).Add(a, b) }
func minus(a, b *big.Int) *big.Int { return new(big.Int).Sub(a, b) }
func short(want, have *big.Int) *big.Int {
	if r := minus(want, have); r.Sign() > 0 {
		return r
	}
	return num(0)
}
func bits(n *big.Int) int { return max(n.BitLen(), 1) }

type res struct {
	v      *Val
	ev     M // the paid event that made it, nil for a bare none
	origin M // of a bare none
	wit    M // the payment that an argument names
}

type bound1 struct { // what a binder holds
	v   *Val
	src M
}

type act struct {
	id   int
	f    *defn
	env  map[binderKey]bound1
	args []bound1
}
type binderKey struct {
	kind byte
	occ  string
	idx  int
}

type run struct {
	d        *doc
	observer string
	out      strings.Builder
	ctx      M
	w, c     *big.Int // available
	pw, pc   *big.Int // paid
	prefix   int
	acts     int
	formed   int
	last     Pair
	visits   map[string]int
	pArgs    []M
	pCons    []M
	pPrim    []M
	open     []M
	empty    *Val
	none     *Val
	selDebit any
	selAvail any
	initial  Pair
}

type finished struct{}

func (r *run) head(kind string) M {
	return M{"batch": r.d.batch, "start": r.d.start, "observer": r.observer, "kind": kind}
}

func at(def, occ string) M { return M{"definition": def, "occurrence": occ, "site": def + "." + occ} }

func merge(a M, bs ...M) M {
	r := M{}
	for k, v := range a {
		r[k] = v
	}
	for _, b := range bs {
		for k, v := range b {
			r[k] = v
		}
	}
	return r
}

func ptrs(l []M) L {
	r := L{}
	for _, m := range l {
		r = append(r, m)
	}
	return r
}

// ---- the store

func (d *doc) store() (empty, none *Val, zero bool) {
	var make func(l string) *Val
	make = func(l string) *Val {
		e := d.pool[l]
		if e.val != nil {
			return e.val
		}
		v := &Val{kind: e.kind, n: e.n, choice: e.choice, count: e.count, alt: e.alt, ref: l}
		for _, k := range e.kids {
			v.kids = append(v.kids, make(k))
		}
		if e.kind == 'n' && e.n.Sign() == 0 {
			v.ref = L{"canonical", "natural-zero"}
		}
		e.val = v
		if e.kind == 't' && len(v.kids) == 0 {
			empty = v
		}
		if e.kind == 'c' && v.choice == "option" && v.alt.Sign() == 0 && v.kids[0].kind == 't' && len(v.kids[0].kids) == 0 {
			none = v
		}
		return v
	}
	for _, l := range d.labels {
		if e := d.pool[l]; e.kind == 'n' {
			make(l)
			zero = zero || e.n.Sign() == 0
		}
	}
	make(d.admit[d.handle])
	for _, dn := range d.defOrder {
		f := d.defs[dn]
		for _, o := range f.order {
			if f.sites[o].op == "literal" {
				make(f.sites[o].name)
			}
		}
	}
	for _, l := range d.builtin {
		make(l)
	}
	if empty == nil {
		empty = &Val{kind: 't', ref: L{"builtin", "empty-tuple"}}
	}
	if none == nil {
		none = &Val{kind: 'c', choice: "option", count: num(2), alt: num(0), kids: []*Val{empty}, ref: L{"builtin", "none"}}
	}
	return
}

func (r *run) form(v *Val) *Val {
	r.formed++
	v.ref = L{"formed", r.formed}
	return v
}

func (v *Val) weight() int {
	if v.kind == 'n' {
		return bits(v.n)
	}
	return 1
}

func (v *Val) header() M {
	switch v.kind {
	case 'n':
		return M{"kind": "natural"}
	case 't':
		return M{"kind": "tuple", "arity": len(v.kids)}
	}
	return M{"kind": "case", "choice": v.choice, "count": v.count, "alternative": v.alt}
}

// ---- one event

type event struct {
	kind      string
	n         M // definition, occurrence, site
	act       any
	source    any
	w, c      *big.Int
	quote     M    // further members of the Quote fragment
	pairCheck bool // work and construction in one check
	size      func() (*big.Int, M)
	evidence  func() (M, Pair, Pair) // for a sized event refused for work
	after     []M                    // fragments between hold and stage
	stage     func(event M) M        // forms the result, gives the members of Stage
	prim      func(state string) M
}

func (r *run) stopSubjects(stop M) {
	for i := len(r.open) - 1; i >= 0; i-- {
		o := r.open[i]
		r.structure(merge(o, M{"transition": "analysis-subject-cut", "stop": stop}))
	}
}

func (r *run) project(p M, accesses L) {
	p["later_readable_state"], p["public_actions"] = M{}, L{}
	if r.observer == "linked-exact" {
		if r.selDebit == nil {
			r.selDebit, r.selAvail = pair(num(0), num(0)), pair(r.w, r.c)
		}
		p["selected_debit"], p["available"] = r.selDebit, r.selAvail
	}
	o := r.head("public-projection")
	o["projection"], o["private_projection_accesses"] = p, accesses
	r.out.WriteString(line(o))
	panic(finished{})
}

func (r *run) structure(m M) {
	o := merge(r.head("private-structure"), m)
	o["start_context"], o["available"], o["committed_prefix"] = r.ctx, pair(r.w, r.c), r.prefix
	r.out.WriteString(line(o))
}

func (r *run) event(e *event) M {
	site := e.n["site"].(string)
	r.visits[site]++
	visit := r.visits[site]
	name := merge(e.n, M{"visit": visit})
	zero := pair(num(0), num(0))
	o := merge(r.head("private-event"), name)
	before := pair(r.w, r.c)
	paid := func() Pair { return pair(r.pw, r.pc) }
	o["start_context"], o["activation"], o["event"], o["source"] = r.ctx, e.act, e.kind, e.source
	o["balances_before"], o["committed_prefix_before"] = before, r.prefix
	o["held_account"], o["request_prefix"], o["trail_prefix"] = L{}, L{}, L{}
	o["initial"], o["outstanding"] = r.initial, zero
	o["pending_arguments"] = ptrs(r.pArgs)
	if len(r.pCons) > 0 {
		o["pending_construction"] = ptrs(r.pCons)
	}
	if len(r.pPrim) > 0 {
		o["pending_primitives"] = ptrs(r.pPrim)
	}
	var frags, reached, consumed, released L
	frags, reached, consumed, released = L{}, L{}, L{}, L{}
	scheduled := ""
	if d := r.d; d.sched && site == d.sD+"."+d.sO && d.sV.Cmp(num(visit)) == 0 {
		scheduled = d.after
	}
	end := func(phase string, requested, deficits any) {
		o["phase"], o["requested"], o["deficits"], o["fragments"] = phase, requested, deficits, frags
		o["holds_reached"], o["holds_consumed"], o["holds_released"] = reached, consumed, released
		o["settled"], o["committed_pair"], o["committed_prefix_after"], o["latest_debit"] = pair(r.w, r.c), paid(), r.prefix, r.last
		if _, ok := o["attempted_debit"]; !ok {
			o["attempted_debit"], o["debit_attempted"], o["event_debit"] = nil, false, zero
		}
		r.out.WriteString(line(o))
	}
	hostStop := func(outstanding Pair) M {
		s := merge(name, M{"after": scheduled, "cause": r.d.cause, "phase": "HostStop", "committed_pair": paid(), "committed_prefix": r.prefix, "outstanding_at_stop": outstanding})
		if scheduled != "before-quote" {
			s["scheduled_stage"] = map[string]string{"hold": "after_full_hold", "commit": "after_commit"}[scheduled]
		}
		return s
	}
	interrupted := func(s M) {
		r.stopSubjects(s)
		r.project(M{"stop": M{"cause": r.d.cause}}, L{})
	}
	refused := func(phase, axis string, requested, deficits any) {
		s := merge(name, M{"axis": axis, "limiting_scope": "serial-root", "phase": phase})
		o["terminal"] = M{"stop": s}
		if e.prim != nil {
			o["primitive"] = e.prim("unreached")
		}
		end(phase, requested, deficits)
		if e.kind == "call" && r.d.defs[e.source.(M)["target"].(string)].ruled {
			r.ruleLine(e, visit, M{"phase": "WorkCheck", "selection": "unreached"})
		}
		r.stopSubjects(s)
		r.project(M{"stop": M{"axis": axis}}, L{})
	}
	if scheduled == "before-quote" {
		s := hostStop(zero)
		o["terminal"], o["pending_loops"], o["pending_primitives"] = M{"stop": s}, L{}, ptrs(r.pPrim)
		end("HostStop", nil, nil)
		interrupted(s)
	}
	// Quote and the checks
	var c any = e.c
	if e.size != nil {
		c = nil
	}
	frags = append(frags, merge(e.quote, M{"phase": "Quote", "requested": Pair{e.w, c}}))
	dw := short(e.w, r.w)
	if e.pairCheck {
		dc := short(e.c, r.c)
		frags = append(frags, M{"phase": "PairCheck", "work_affordable": dw.Sign() == 0, "construction_affordable": dc.Sign() == 0})
		if dw.Sign() > 0 {
			refused("PairCheck", "work", pair(e.w, e.c), pair(dw, dc))
		}
		if dc.Sign() > 0 {
			refused("PairCheck", "construction", pair(e.w, e.c), pair(dw, dc))
		}
	} else {
		f := M{"phase": "WorkCheck", "affordable": dw.Sign() == 0}
		frags = append(frags, f)
		if dw.Sign() > 0 {
			if e.size != nil {
				w, req, def := e.evidence()
				f["size_pass"], f["width_evidence"] = "unreached", w
				w["symbolic_deficit"].(M)["visit"] = visit
				def.w = dw
				refused("WorkCheck", "work", req, def)
			}
			refused("WorkCheck", "work", pair(e.w, e.c), pair(dw, num(0)))
		}
	}
	full := M{"phase": "FullHold"}
	if e.size != nil {
		h := pair(e.w, num(0))
		reached = append(reached, h)
		frags = append(frags, M{"phase": "WorkHold", "pair": h, "unreserved": pair(minus(r.w, e.w), r.c)})
		size, reads := e.size()
		e.c = size
		frags = append(frags, reads)
		if dc := short(size, r.c); dc.Sign() > 0 {
			released = append(released, h)
			frags = append(frags, M{"phase": "ConstructionCheck", "affordable": false, "deficit": dc}, M{"phase": "Release", "pair": h})
			refused("ConstructionCheck", "construction", pair(e.w, e.c), pair(num(0), dc))
		}
		full["replaces"] = h
	}
	p := pair(e.w, e.c)
	reached = append(reached, p)
	full["pair"], full["unreserved"] = p, pair(minus(r.w, e.w), minus(r.c, e.c))
	frags = append(frags, full)
	if scheduled == "hold" {
		s := hostStop(p)
		released = append(released, p)
		frags = append(frags, M{"phase": "HostStop", "after": "hold", "cause": r.d.cause, "outstanding": p}, M{"phase": "Release", "pair": p})
		o["terminal"] = M{"stop": s}
		if e.prim != nil {
			o["primitive"] = e.prim("hold")
		}
		end("HostStop", p, zero)
		interrupted(s)
	}
	for _, a := range e.after {
		frags = append(frags, a)
	}
	r.prefix++
	actName := e.act
	if e.kind == "entry" {
		actName = 1
	}
	pe := merge(name, M{"activation": actName, "commit_ordinal": r.prefix})
	st := e.stage(pe)
	frags = append(frags, merge(st, M{"phase": "Stage"}), M{"phase": "Commit", "debit": p, "paid_event": pe, "publication": st})
	r.w, r.c = minus(r.w, e.w), minus(r.c, e.c)
	r.pw, r.pc = plus(r.pw, e.w), plus(r.pc, e.c)
	r.last = p
	consumed = append(consumed, p)
	o["attempted_debit"], o["debit_attempted"], o["event_debit"] = p, true, p
	if e.prim != nil {
		o["primitive"] = e.prim("commit")
	}
	if d := r.d; r.selDebit == nil && site == d.selD+"."+d.selO && d.selV.Cmp(num(visit)) == 0 {
		r.selDebit, r.selAvail = p, pair(r.w, r.c)
	}
	t := M{"commit": pe}
	o["terminal"] = t
	if scheduled == "commit" {
		t["stop"] = hostStop(zero)
	}
	end("Commit", p, zero)
	if scheduled == "commit" {
		interrupted(t["stop"].(M))
	}
	return pe
}

// ---- expressions

func done(x res) M { // how a finished child is named
	if x.ev == nil {
		return M{"origin": x.origin, "reference": x.v.ref}
	}
	return M{"paid_event": x.ev, "reference": x.v.ref}
}

func (r *run) reach(a *act, occ string) res {
	n := a.f.sites[occ]
	me := at(a.f.name, occ)
	ref := func(v *Val) func(M) M { return func(M) M { return M{"reference": v.ref} } }
	paid := func(v *Val, ev M) res { return res{v: v, ev: ev, wit: ev} }
	switch n.op {
	case "local":
		b := a.get(n.b)
		ev := r.event(&event{kind: "local", n: me, act: a.id, source: b.src, w: num(1), c: num(0), stage: ref(b.v)})
		return paid(b.v, ev)
	case "literal":
		v := r.d.pool[n.name].val
		ev := r.event(&event{kind: "literal", n: me, act: a.id, source: M{"literal": n.name, "reference": v.ref}, w: num(1), c: num(0), stage: ref(v)})
		return paid(v, ev)
	case "let":
		x := r.reach(a, n.kids[0])
		src := M{"binder": n.def + "." + occ, "bound_at_prefix": r.prefix, "let_site": me, "reference": x.v.ref}
		if x.ev == nil {
			src["initializer_origin"] = x.origin
		} else {
			src["initializer_paid_event"] = x.ev
		}
		r.structure(merge(me, src, M{"activation": a.id, "transition": "let-extension"}))
		a.env[binderKey{'l', occ, 0}] = bound1{x.v, merge(src, M{"activation": a.id})}
		return r.reach(a, n.kids[1])
	case "case_of":
		return r.analysis(a, n, me)
	case "call":
		return r.call(a, n, me)
	case "tuple", "case":
		return r.formation(a, n, me)
	}
	return r.primitive(a, n, me)
}

func (a *act) get(b *binder) bound1 {
	if b.kind == 'p' {
		return a.args[b.idx]
	}
	if b.kind == 'a' {
		return a.env[binderKey{'a', b.occ, b.idx}]
	}
	return a.env[binderKey{b.kind, b.occ, 0}]
}

// child evaluates the operands while a frame for them stands on its stack.
func (r *run) children(a *act, n *node, me M, stack *[]M, frame M) ([]res, L) {
	var got []res
	completed := L{}
	base := len(*stack)
	for i, k := range n.kids {
		f := merge(me, frame, M{"activation": a.id, "child": k, "position": i + 1, "completed": completed})
		if stack == &r.pCons {
			reads := L{}
			for j, x := range got {
				reads = append(reads, contribution(j, x))
			}
			f["contribution_reads"] = reads
		}
		*stack = append((*stack)[:base:base], f)
		x := r.reach(a, k)
		got = append(got, x)
		m := done(x)
		m["position"] = i + 1
		if stack == &r.pArgs {
			if x.ev != nil {
				m["paid_event"] = x.wit
			}
		} else {
			m["site"] = at(n.def, k)
		}
		completed = append(completed[:len(completed):len(completed)], m)
	}
	*stack = (*stack)[:base:base]
	return got, completed
}

func contribution(i int, x res) M {
	return M{"access": "argument-contribution", "contribution": x.v.weight(), "phase": "OperandObtained", "position": i + 1, "reference": x.v.ref}
}

func (r *run) formation(a *act, n *node, me M) res {
	got, completed := r.children(a, n, me, &r.pCons, M{"event": n.op})
	sum := 0
	reads := L{}
	var kids []*Val
	slots := L{}
	for i, x := range got {
		sum += x.v.weight()
		reads = append(reads, contribution(i, x))
		kids = append(kids, x.v)
		slots = append(slots, x.v.ref)
	}
	j := len(got)
	src := M{"operands": completed}
	v := &Val{kind: 't', kids: kids}
	if n.op == "case" {
		v = &Val{kind: 'c', kids: kids, choice: n.name, alt: n.alt, count: r.d.resolve(n.name).count}
		src["choice"], src["alternative"], src["count"] = v.choice, v.alt, v.count
	}
	ev := r.event(&event{kind: n.op, n: me, act: a.id, source: src, w: num(sum + j + 1), c: num(j + 1), pairCheck: true,
		quote: M{"arity": j, "contribution_reads": reads},
		stage: func(M) M { r.form(v); return M{"header": v.header(), "reference": v.ref, "slots": slots} }})
	return res{v: v, ev: ev, wit: ev}
}

func operandHeader(i int, x res, arity bool) M {
	h := M{"access": "operand-header", "contribution": x.v.weight(), "kind": x.v.header()["kind"], "phase": "Quote", "position": i + 1, "reference": x.v.ref}
	if x.v.kind == 'n' {
		h["width"] = bits(x.v.n)
	}
	if x.v.kind == 't' && arity {
		h["arity"] = len(x.v.kids)
	}
	return h
}

func (r *run) primitive(a *act, n *node, me M) res {
	got, completed := r.children(a, n, me, &r.pPrim, M{"event": n.op})
	headers := L{}
	sum := 0
	naturals := true
	for i, x := range got {
		headers = append(headers, operandHeader(i, x, n.op == "length"))
		sum += x.v.weight()
		naturals = naturals && x.v.kind == 'n'
	}
	e := &event{kind: n.op, n: me, act: a.id, source: M{"operands": completed}, quote: M{"operand_headers": headers}}
	var out *Val
	none := func(m M) func(M) M {
		return func(M) M { out = r.none; return merge(m, M{"reference": r.none.ref}) }
	}
	admitted := M{"kind": "admitted-none", "reference": r.none.ref}
	x := got[0].v
	switch {
	case n.op == "length" && x.kind == 't':
		j := num(len(x.kids))
		e.w, e.c, e.pairCheck = num(1+bits(j)), num(bits(j)), true
		e.stage = func(M) M {
			out = r.form(&Val{kind: 'n', n: j})
			return M{"accesses": L{}, "arity": j, "reference": out.ref, "result_source": M{"kind": "arity", "reference": out.ref}, "route": "tuple", "width": bits(j)}
		}
	case n.op == "length", n.op == "get" && (x.kind != 't' || got[1].v.kind != 'n'):
		e.w, e.c = num(sum+1), num(0)
		e.stage = none(M{"accesses": L{}, "result_source": admitted, "route": "wrong-kind"})
	case n.op == "get":
		e.w, e.c = num(sum+1), num(0)
		i, j := got[1].v, len(x.kids)
		inside := i.n.Cmp(num(j)) < 0
		reads := L{}
		if j > 0 && bits(i.n) <= bits(num(j)) {
			reads = append(reads, M{"access": "index-value", "phase": "PositionCheck", "position": 2, "reference": i.ref, "value": i.n})
		}
		e.after = []M{{"phase": "PositionCheck", "accesses": reads, "arity": j, "in_range": inside, "index": i.ref, "tuple": x.ref}}
		e.stage = none(M{"accesses": L{}, "result_source": admitted, "route": "out-of-range"})
		if inside {
			k := int(i.n.Int64())
			e.stage = func(M) M {
				out = x.kids[k]
				return M{"accesses": L{M{"access": "field-slot", "index": k, "obtained_reference": out.ref, "phase": "Stage", "position": 1, "reference": x.ref}},
					"reference": out.ref, "result_source": M{"kind": "field-slot", "reference": out.ref}, "route": "in-range"}
			}
		}
	case !naturals:
		e.w, e.c = num(sum+1), num(0)
		price := M{"R": 0, "T": 0, "alpha": sum, "gamma": 1, "contributions": L{got[0].v.weight(), got[1].v.weight()}, "route": "wrong-kind"}
		e.quote[map[string]string{"add": "wrong_kind_add_price", "sub": "wrong_kind_sub_price", "compare": "b8_price"}[n.op]] = price
		e.stage = none(M{"construction": 0})
		e.prim = func(s string) M {
			if s == "commit" {
				return M{"position_check": "unreached", "result_source": admitted, "route": "wrong-kind"}
			}
			return M{"position_check": "unreached", "result_source": "unreached", "route": "unreached"}
		}
	case n.op == "compare":
		r.compare(e, got, &out)
	default:
		r.arithmetic(e, n, got, &out)
	}
	ev := r.event(e)
	return res{v: out, ev: ev, wit: ev}
}

func digitRead(i, pos int, x *Val) M {
	return M{"digit": int(x.n.Bit(i)), "index": i, "position": pos, "reference": x.ref}
}

func (r *run) compare(e *event, got []res, out **Val) {
	x, y := got[0].v, got[1].v
	a, b := bits(x.n), bits(y.n)
	m := max(a, b)
	p := bits(num(2 * (a + b + 2)))
	g := 1
	witness := M{"method": "width", "widths": L{a, b}, "digit_reads": L{}}
	if a == b {
		g = 1 + 2*m
		reads := L{}
		var first any
		for i := m - 1; i >= 0; i-- {
			reads = append(reads, merge(digitRead(i, 1, x), M{"sweep": "compare"}), merge(digitRead(i, 2, y), M{"sweep": "compare"}))
			if x.n.Bit(i) != y.n.Bit(i) {
				first = i
				break
			}
		}
		witness = M{"method": "digits", "first_difference": first, "digit_reads": reads}
	}
	e.w, e.c, e.pairCheck = num(a+b+3+4*p+g), num(2), true
	e.quote["b8_price"] = M{"R": 3, "T": 4 * p, "a": a, "b": b, "alpha": a + b, "gamma": g, "m": m, "p": p, "route": "natural-compare"}
	e.stage = func(M) M {
		*out = r.form(&Val{kind: 'c', choice: "order", count: num(3), alt: num(x.n.Cmp(y.n) + 1), kids: []*Val{r.empty}})
		return M{"construction": 2, "header": (*out).header(), "order_witness": witness, "reference": (*out).ref, "slots": L{r.empty.ref},
			"payload_source": M{"kind": "admitted-empty-tuple", "reference": r.empty.ref}}
	}
	e.prim = func(s string) M {
		if s == "commit" {
			return M{"result_source": M{"kind": "order-case", "reference": (*out).ref}, "route": "natural-compare"}
		}
		return M{"position_check": "unreached", "result_source": "unreached", "route": "unreached"}
	}
}

func (r *run) arithmetic(e *event, n *node, got []res, out **Val) {
	x, y := got[0].v, got[1].v
	a, b := bits(x.n), bits(y.n)
	m := max(a, b)
	p := bits(num(2 * (a + b + 2)))
	R, word, expr := m+1, "sum", "max(0,bits(left+right)-C)"
	sum := plus(x.n, y.n)
	lo, hi, set := m, m+1, true
	if a == b && a >= 2 {
		lo = a + 1
	}
	if n.op == "sub" {
		R, word, expr = a, "difference", "max(0,bits(max(left-right,0))-C)"
		sum = short(x.n, y.n)
		switch {
		case a < b:
			lo, hi, set = 1, 1, false
		case a == b:
			lo, hi, set = 1, max(1, a-1), false
		case a == b+1:
			lo, hi, set = 1, a, false
		default:
			lo, hi = a-1, a
		}
	}
	size := bits(sum)
	w := a + b + R + 4*p + 2*(m+1)
	e.w = num(w)
	e.quote["natural_"+n.op+"_price"] = M{"R": R, "T": 4 * p, "left_width": a, "right_width": b, "m": m, "p": p, "work": w}
	e.size = func() (*big.Int, M) {
		reads := L{}
		for i := 0; i < m; i++ {
			if i < a {
				reads = append(reads, digitRead(i, 1, x))
			}
			if i < b {
				reads = append(reads, digitRead(i, 2, y))
			}
		}
		return num(size), M{"phase": "SizePass", "construction": size, "digit_reads": reads}
	}
	e.evidence = func() (M, Pair, Pair) {
		dlo, dhi := short(num(lo), r.c), short(num(hi), r.c)
		image := func(p, q *big.Int) M {
			if !set {
				return M{"kind": "interval", "lower": p, "upper": q}
			}
			if p.Cmp(q) == 0 {
				return M{"kind": "set", "members": L{p}}
			}
			return M{"kind": "set", "members": L{p, q}}
		}
		class := "undetermined"
		if dhi.Sign() == 0 {
			class = "sufficient"
		} else if dlo.Sign() > 0 {
			class = "short"
		}
		var width, deficit any
		if lo == hi {
			width = lo
		}
		if dlo.Cmp(dhi) == 0 {
			deficit = dlo
		}
		return M{"classification": class, "possible_widths": image(num(lo), num(hi)), "deficit_image": image(dlo, dhi), "exact_width": width, "exact_deficit": deficit, "minimum": dlo,
			"symbolic_deficit": merge(e.n, M{"C": r.c, "expression": expr, "operands": L{x.ref, y.ref}, "price_row": n.op, "profile": r.d.profile})}, Pair{e.w, width}, Pair{nil, deficit}
	}
	e.stage = func(M) M {
		*out = r.form(&Val{kind: 'n', n: sum})
		return M{"accesses": L{M{"access": "natural-payload", "phase": "Stage", "position": 1, "reference": x.ref}, M{"access": "natural-payload", "phase": "Stage", "position": 2, "reference": y.ref}},
			"binary_digits": sum.Text(2), "natural": sum, "reference": (*out).ref, "width": size}
	}
	e.prim = func(s string) M {
		q := M{"position_check": "unreached", "result_source": "unreached", "route": "unreached"}
		if s != "unreached" {
			q["route"] = "natural-" + n.op
		}
		if s == "commit" {
			q["result_source"] = M{"kind": "constructed-" + word, "reference": (*out).ref}
		}
		return q
	}
}

// ---- calls and rules

func (r *run) call(a *act, n *node, me M) res {
	got, _ := r.children(a, n, me, &r.pArgs, M{"target": n.name})
	f := r.d.defs[n.name]
	ready := L{}
	formals := L{}
	for i, x := range got {
		m := done(x)
		m["position"], m["paid_event"] = i+1, x.wit
		ready = append(ready, m)
		formals = append(formals, f.name+"."+f.params[i])
	}
	b := &act{f: f, env: map[binderKey]bound1{}}
	e := &event{kind: "call", n: me, act: a.id, source: M{"child_sites": strs(n.kids), "formals": formals, "target": n.name}, w: num(1), c: num(0), quote: M{"prepayment": ready},
		stage: func(ev M) M {
			r.acts++
			b.id = r.acts
			l := L{}
			for i, x := range got {
				s := M{"binder": formals[i], "bound_by_commit": ev["commit_ordinal"], "reference": x.v.ref}
				b.args = append(b.args, bound1{x.v, s})
				l = append(l, s)
			}
			return M{"activation": b.id, "bindings": l, "definition": f.name}
		}}
	ev := r.event(e)
	body := f.root
	if f.ruled {
		body = r.choose(e, ev, b, got)
	}
	y := r.reach(b, body)
	return res{v: y.v, ev: ev, wit: ev} // what a call returns is named after the call, also a bare none
}

func (r *run) ruleLine(e *event, visit any, m M) {
	src := e.source.(M)
	r.structure(merge(e.n, m, M{"activation": e.act, "visit": visit, "target": src["target"], "ready_arguments": e.quote["prepayment"], "transition": "rule-selection"}))
}

func (r *run) choose(e *event, ev M, b *act, got []res) string {
	rejected := L{}
	for i, u := range b.f.rules {
		accesses, sub := L{}, L{}
		env := map[binderKey]bound1{}
		var fail M
		position := 0
		for k, p := range u.pats {
			v := got[k].v
			for depth := 0; ; depth++ {
				acc := func(what string, m M) {
					accesses = append(accesses, merge(m, M{"access": what, "parameter_position": k + 1, "payload_depth": depth, "phase": "RuleSelection", "reference": v.ref}))
				}
				if p == nil {
					acc("empty-payload-header", M{"header": v.header()})
					if v.kind != 't' || len(v.kids) > 0 {
						fail = M{"payload_depth": depth, "reason": "non-empty-payload"}
					}
					break
				}
				if p.isVar {
					s := M{"activation": b.id, "argument_paid_event": got[k].wit, "argument_reference": got[k].v.ref, "binder": b.f.name + ".r" + num(i).String() + "." + p.v,
						"bound_at_prefix": r.prefix, "parameter_position": k + 1, "payload_depth": depth, "reference": v.ref, "rule": i}
					if got[k].ev == nil {
						s["argument_origin"] = got[k].origin
					}
					sub = append(sub, s)
					env[binderKey{'r', p.v, 0}] = bound1{v, s}
					break
				}
				acc("pattern-header", M{"header": v.header()})
				if v.kind != 'c' {
					fail = M{"payload_depth": depth, "reason": "non-case"}
					break
				}
				count := r.d.resolve(p.name).count
				if v.choice != p.name || v.alt.Cmp(p.alt) != 0 {
					fail = M{"payload_depth": depth, "reason": "different-tag", "expected": L{p.name, count, p.alt}, "observed": L{v.choice, v.count, v.alt}}
					break
				}
				acc("pattern-payload-reference", M{"obtained_reference": v.kids[0].ref})
				p, v = p.kid, v.kids[0]
			}
			if fail != nil {
				position = k + 1
				break
			}
		}
		if fail == nil {
			r.ruleLine(e, ev["visit"], M{"phase": "RuleSelection", "selection": "matched", "callee_activation": b.id, "call_commit_ordinal": ev["commit_ordinal"], "rejected": rejected,
				"selected": M{"accesses": accesses, "body": at(b.f.name, u.body), "rule": i, "substitution": sub}})
			b.env = env
			return u.body
		}
		rejected = append(rejected, M{"accesses": accesses, "discarded_bindings": sub, "failing_position": position, "failure": fail, "rule": i})
	}
	refs := L{}
	args := L{}
	accesses := L{}
	for i, x := range got {
		refs = append(refs, x.v.ref)
		args = append(args, r.render(x.v, true, &accesses, M{"failure_argument": i + 1}))
	}
	r.ruleLine(e, ev["visit"], M{"phase": "RuleSelection", "selection": "unmatched", "callee_activation": b.id, "call_commit_ordinal": ev["commit_ordinal"], "rejected": rejected,
		"failure": M{"definition": b.f.name, "argument_references": refs, "held": L{}}})
	r.project(M{"failure": M{"held": L{}, "payload": M{"definition": b.f.name, "arguments": args}}}, accesses)
	return ""
}

// ---- analyses

func (r *run) analysis(a *act, n *node, me M) res {
	key := "analysis " + me["site"].(string)
	r.visits[key]++
	visit := r.visits[key]
	count := r.d.resolve(n.name).count
	base := merge(me, M{"activation": a.id, "visit": visit, "choice": L{n.name, count}, "subject_site": at(n.def, n.kids[0]), "subject_prefix_before": r.prefix})
	r.structure(merge(base, M{"transition": "analysis-enter"}))
	r.open = append(r.open, base)
	s := r.reach(a, n.kids[0])
	r.open = r.open[:len(r.open)-1]
	origin := s.ev
	if origin == nil {
		origin = s.origin
	}
	accesses := L{M{"access": "subject-header", "phase": "AnalysisSelection", "reference": s.v.ref}}
	line := func(sel M) {
		r.structure(merge(base, M{"transition": "analysis-select", "accesses": accesses, "selection": sel, "subject_header": s.v.header(), "subject_origin": origin, "subject_reference": s.v.ref}))
	}
	if s.v.kind != 'c' || s.v.choice != n.name {
		line(M{"kind": "Q-CaseNone", "reference": r.none.ref})
		return res{v: r.none, wit: s.wit, origin: merge(me, M{"activation": a.id, "origin": "Q-CaseNone", "visit": visit})}
	}
	for i, m := range n.arms {
		if m.num.Cmp(s.v.alt) != 0 {
			continue
		}
		v := s.v.kids[0]
		accesses = append(accesses, M{"access": "payload-reference", "obtained_reference": v.ref, "phase": "AnalysisSelection", "reference": s.v.ref})
		b := M{"activation": a.id, "analysis_site": me, "analysis_visit": visit, "binder": me["site"].(string) + ".b" + num(i).String(), "bound_at_prefix": r.prefix,
			"branch_position": i, "reference": v.ref, "subject_origin": origin, "subject_reference": s.v.ref}
		line(M{"kind": "branch", "position": i, "binding": b, "body": at(n.def, m.body)})
		a.env[binderKey{'a', n.occ, i}] = bound1{v, b}
		return r.reach(a, m.body)
	}
	line(M{"kind": "else", "body": at(n.def, n.els)})
	return r.reach(a, n.els)
}

// ---- the result

func (r *run) render(v *Val, top bool, acc *L, more M) any {
	add := func(m M) {
		*acc = append(*acc, merge(m, more, M{"observer": r.observer, "phase": "Projection", "reference": v.ref}))
	}
	if v.kind == 'n' {
		add(M{"access": "natural-payload"})
		if top {
			return v.n
		}
		return v.n.String()
	}
	add(M{"access": "construction-header"})
	var parts []string
	for i, k := range v.kids {
		add(M{"access": "construction-slot", "obtained_reference": k.ref, "position": i + 1})
		parts = append(parts, r.render(k, false, acc, more).(string))
	}
	s := strings.Join(parts, ",")
	if v.kind == 't' {
		return "⟨" + s + "⟩"
	}
	return v.choice + "." + v.alt.String() + "(" + s + ")"
}

func (d *doc) run(observer string) (out string) {
	r := &run{d: d, observer: observer, w: d.gw, c: d.gc, pw: num(0), pc: num(0), visits: map[string]int{}}
	r.last, r.initial = pair(num(0), num(0)), pair(d.gw, d.gc)
	var zero bool
	r.empty, r.none, zero = d.store()
	in := d.pool[d.admit[d.handle]].val
	ds := d.ctx.get("descriptors")
	choices := M{}
	for k, c := range builtins {
		choices[k] = c
	}
	for _, x := range d.decls {
		choices[x.name] = x.count
	}
	c := M{"admitted_input": in.ref, "choices": choices, "descriptors": M{"canonical": ds.get("canonical").s, "hash": ds.get("hash").s, "profile": d.profile},
		"entry": d.entry.name, "grant": M{"W": d.gw, "C": d.gc}, "offered": L{d.handle}, "selection": L{d.selD, d.selO, d.selV}, "schedule": "no-external-interruption"}
	for _, k := range []string{"admission", "admission_map", "build", "export", "program", "scope"} {
		c[k] = d.ctx.get(k).s
	}
	if d.sched {
		c["schedule"] = M{"selection": L{d.sD, d.sO, d.sV}, "after": d.after, "cause": d.cause}
	}
	if zero {
		c["canonical_zero"] = L{"canonical", "natural-zero"}
	}
	if d.profile == "a3b-pair" {
		cover, effects := M{}, L{}
		for n, f := range d.defs {
			if !f.ruled {
				continue
			}
			cover[n] = "coverage-unestablished"
			for _, u := range f.rules {
				if allVars(u) {
					cover[n] = "all-variable-head"
				}
			}
			if cover[n] != "all-variable-head" {
				effects = L{"unmatched-call"}
			}
		}
		c["meaning_manifest"] = M{"head_coverage": cover, "possible_effects": effects}
	}
	r.ctx = c
	defer func() {
		if x := recover(); x != nil {
			if _, ok := x.(finished); !ok {
				panic(x)
			}
		}
		out = r.out.String()
	}()
	a := &act{f: d.entry, env: map[binderKey]bound1{}, id: 1}
	name := d.entry.name + "." + d.entry.params[0]
	r.event(&event{kind: "entry", n: at(d.entry.name, "entry"), act: nil, source: M{"binder": name, "handle": d.handle, "reference": in.ref}, w: num(1), c: num(0),
		stage: func(M) M {
			r.acts++
			s := M{"binder": name, "bound_by_commit": 1, "reference": in.ref}
			a.args = []bound1{{in, s}}
			return M{"activation": 1, "bindings": L{s}, "definition": d.entry.name}
		}})
	y := r.reach(a, d.entry.root)
	acc := L{}
	result := r.render(y.v, true, &acc, nil)
	r.project(M{"result": result}, acc)
	return
}
