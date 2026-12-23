package main

// The document: shape, names, scope, catalogue. Every breach is a refusal before anything else is judged.

import (
	"fmt"
	"math/big"
	"strings"
)

type Val struct { // a stored value and its logical name
	kind   byte // 'n' 't' 'c'
	n      *big.Int
	kids   []*Val
	choice string
	count  *big.Int
	alt    *big.Int
	ref    any
}

type entry struct { // a pool entry
	kind          byte
	n             *big.Int
	kids          []string
	choice        string
	count, alt    *big.Int
	id            string
	val           *Val
	state         int
	grounds, size int
}

type node struct {
	def, occ string
	op       string // local literal let call tuple case case_of add sub compare length get
	name     string // binder, label, target or choice
	kids     []string
	alt      *big.Int
	arms     []arm
	els      string
	hasElse  bool
	b        *binder
}
type arm struct {
	num  *big.Int
	body string
}
type binder struct {
	kind byte // 'p' 'l' 'a' 'r'
	name string
	idx  int
	occ  string
}
type pattern struct {
	v     string
	isVar bool
	name  string
	alt   *big.Int
	kid   *pattern
}
type rule struct {
	pats []*pattern
	body string
}
type defn struct {
	name   string
	params []string
	order  []string
	sites  map[string]*node
	root   string
	ruled  bool
	rules  []rule
}
type decl struct {
	name  string
	count *big.Int
}
type doc struct {
	batch, start  string
	ctx           *J
	profile       string
	labels        []string
	pool          map[string]*entry
	admit         map[string]string
	handle        string
	gw, gc        *big.Int
	decls         []decl
	defs          map[string]*defn
	defOrder      []string
	entry         *defn
	selD, selO    string
	selV          *big.Int
	builtin       []string
	sched         bool
	sD, sO, after string
	sV            *big.Int
	cause         string
}

func shape(j *J, k byte, what string) *J {
	if j == nil {
		refuse("%s is missing", what)
	}
	if j.k != k {
		refuse("%s must be %s", what, map[byte]string{'o': "an object", 'a': "a list", 's': "a string", 'n': "a natural number"}[k])
	}
	return j
}
func text(j *J, what string) string      { return shape(j, 's', what).s }
func natural(j *J, what string) *big.Int { return shape(j, 'n', what).n }
func members(j *J, what string, all bool, names ...string) {
	shape(j, 'o', what)
	for _, k := range j.keys {
		ok := false
		for _, n := range names {
			ok = ok || n == k
		}
		if !ok {
			refuse("%s has a member %q that this edition doesn't admit", what, k)
		}
	}
	if all {
		for _, n := range names {
			if j.get(n) == nil {
				refuse("%s has no member %q", what, n)
			}
		}
	}
}

func triple(j *J, what string) (string, string, *big.Int) {
	shape(j, 'a', what)
	if len(j.vals) != 3 {
		refuse("%s must have three parts: definition, occurrence, visit", what)
	}
	return text(j.vals[0], what+", definition"), text(j.vals[1], what+", occurrence"), natural(j.vals[2], what+", visit")
}

func plainName(s, what string) {
	if s == "" {
		refuse("%s is empty", what)
	}
	if strings.Contains(s, ".") {
		refuse("%s %q has a dot", what, s)
	}
}

func decode(j *J) *doc {
	members(j, "the document", true, "batch", "start", "context", "pool", "admissions", "offered", "grant", "declarations", "program", "selection", "builtin_pool")
	d := &doc{pool: map[string]*entry{}, admit: map[string]string{}, defs: map[string]*defn{}}
	d.batch, d.start = text(j.get("batch"), "batch"), text(j.get("start"), "start")
	c := j.get("context")
	d.ctx = c
	members(c, "the context", true, "admission", "admission_map", "build", "descriptors", "export", "program", "schedule", "scope")
	for _, k := range []string{"admission", "admission_map", "build", "export", "program", "scope"} {
		text(c.get(k), "context "+k)
	}
	ds := c.get("descriptors")
	members(ds, "the descriptors", true, "canonical", "hash", "profile")
	for k, want := range map[string]string{"canonical": "K0", "hash": "H0"} {
		if got := text(ds.get(k), "descriptor "+k); got != want {
			refuse("the descriptor %s is %q and must be %s", k, got, want)
		}
	}
	d.profile = text(ds.get("profile"), "the profile")
	if d.profile != "a3a-pair" && d.profile != "a3b-pair" {
		refuse("the profile %q is not of edition 3", d.profile)
	}
	if c.get("export").s != "b" {
		refuse("the export must be b")
	}
	if c.get("scope").s != "serial-root" {
		refuse("the scope must be serial-root")
	}
	d.decodePool(j.get("pool"))
	a := shape(j.get("admissions"), 'o', "the admissions")
	for i, h := range a.keys {
		l := text(a.vals[i], "an admission")
		if d.pool[l] == nil {
			refuse("the handle %q maps to %q, which the pool doesn't have", h, l)
		}
		d.admit[h] = l
	}
	o := shape(j.get("offered"), 'a', "the offer")
	if len(o.vals) != 1 {
		refuse("exactly one handle must be offered, not %d", len(o.vals))
	}
	d.handle = text(o.vals[0], "the offered handle")
	g := j.get("grant")
	members(g, "the grant", false, "W", "C")
	if x := g.get("W"); x != nil {
		d.gw = natural(x, "grant W")
	}
	if x := g.get("C"); x != nil {
		d.gc = natural(x, "grant C")
	}
	d.decodeDecls(j.get("declarations"))
	b := shape(j.get("builtin_pool"), 'a', "builtin_pool")
	for _, x := range b.vals {
		l := text(x, "a label of builtin_pool")
		if d.pool[l] == nil {
			refuse("builtin_pool names %q, which the pool doesn't have", l)
		}
		d.builtin = append(d.builtin, l)
	}
	d.selD, d.selO, d.selV = triple(j.get("selection"), "the selection")
	d.decodeProgram(j.get("program"))
	d.decodeSchedule(c.get("schedule"))
	return d
}

func (d *doc) decodeDecls(j *J) {
	add := func(n string, c *J) {
		if strings.ContainsAny(n, ".(),⟨⟩") {
			refuse("the declared choice %q has a mark of the printed form in its name", n)
		}
		d.decls = append(d.decls, decl{n, natural(c, "the count of a declaration")})
	}
	switch {
	case j.k == 'o':
		for i, k := range j.keys {
			add(k, j.vals[i])
		}
	case j.k == 'a':
		for _, p := range j.vals {
			if p.k != 'a' || len(p.vals) != 2 {
				refuse("a declaration must be a pair of name and count")
			}
			add(text(p.vals[0], "a declared name"), p.vals[1])
		}
	default:
		refuse("the declarations must be an object or a list")
	}
}

func (d *doc) decodePool(j *J) {
	shape(j, 'o', "the pool")
	for i, l := range j.keys {
		v := j.vals[i]
		e := &entry{}
		what := fmt.Sprintf("the pool entry %q", l)
		if v.k == 'n' {
			e.kind, e.n = 'n', v.n
		} else {
			shape(v, 'a', what)
			if len(v.vals) == 0 {
				refuse("%s is empty", what)
			}
			switch tag := text(v.vals[0], what+", its kind"); {
			case tag == "natural" && len(v.vals) == 3:
				w, s := natural(v.vals[1], what+", its width"), text(v.vals[2], what+", its digits")
				if w.Sign() == 0 || w.Cmp(big.NewInt(int64(len(s)))) != 0 {
					refuse("%s has %d digits and says %s", what, len(s), w)
				}
				if strings.Trim(s, "01") != "" {
					refuse("%s has a digit other than 0 and 1", what)
				}
				if len(s) > 1 && s[len(s)-1] != '1' {
					refuse("%s has a zero as its highest digit", what)
				}
				r := []byte(s)
				for a, b := 0, len(r)-1; a < b; a, b = a+1, b-1 {
					r[a], r[b] = r[b], r[a]
				}
				e.kind = 'n'
				e.n, _ = new(big.Int).SetString(string(r), 2)
			case tag == "tuple" && len(v.vals) == 2:
				e.kind = 't'
				for _, x := range shape(v.vals[1], 'a', what+", its fields").vals {
					e.kids = append(e.kids, text(x, what+", a field"))
				}
			case tag == "case" && len(v.vals) == 5:
				e.kind, e.choice = 'c', text(v.vals[1], what+", its choice")
				e.count, e.alt = natural(v.vals[2], what+", its count"), natural(v.vals[3], what+", its number")
				e.kids = []string{text(v.vals[4], what+", its payload")}
			default:
				refuse("%s has no known form", what)
			}
		}
		d.pool[l] = e
		d.labels = append(d.labels, l)
	}
	ids := map[string]string{}
	var visit func(l string) string
	visit = func(l string) string {
		e := d.pool[l]
		if e == nil {
			refuse("the pool entry %q is named and isn't there", l)
		}
		if e.state == 1 {
			refuse("the pool entry %q contains itself", l)
		}
		if e.state == 2 {
			return e.id
		}
		e.state = 1
		k := "n" + fmt.Sprint(e.n)
		if e.kind != 'n' {
			k = fmt.Sprintf("%c%q %v %v", e.kind, e.choice, e.count, e.alt)
			for _, x := range e.kids {
				k += " " + visit(x)
			}
		}
		if o, dup := ids[k]; dup {
			refuse("the pool entries %q and %q have one content", o, l)
		}
		ids[k] = l
		e.id = fmt.Sprint(len(ids))
		e.state = 2
		return e.id
	}
	for _, l := range d.labels {
		visit(l)
	}
}

func (d *doc) decodeSchedule(j *J) {
	if j.k == 's' {
		if j.s != "no-external-interruption" {
			refuse("the schedule %q is unknown", j.s)
		}
		return
	}
	members(j, "the schedule", true, "selection", "after", "cause")
	d.sched = true
	d.sD, d.sO, d.sV = triple(j.get("selection"), "the schedule's selection")
	d.after, d.cause = text(j.get("after"), "the schedule's after"), text(j.get("cause"), "the schedule's cause")
	if d.after != "before-quote" && d.after != "hold" && d.after != "commit" {
		refuse("the schedule stops after %q, which is no phase", d.after)
	}
	if d.sV.Sign() == 0 {
		refuse("the schedule stops at visit zero")
	}
	if k := d.siteKind(d.sD, d.sO); k == "unknown" || k == "structural" {
		refuse("the schedule stops at %s.%s, which is %s", d.sD, d.sO, k)
	}
}

func (d *doc) siteKind(def, occ string) string {
	f := d.defs[def]
	if f == nil {
		return "unknown"
	}
	if occ == "entry" {
		if f == d.entry {
			return "priced"
		}
		return "structural"
	}
	n := f.sites[occ]
	if n == nil {
		return "unknown"
	}
	if n.op == "let" || n.op == "case_of" {
		return "structural"
	}
	return "priced"
}

func (d *doc) decodeProgram(j *J) {
	members(j, "the program", true, "entry", "definitions")
	en := text(j.get("entry"), "the entry")
	ds := shape(j.get("definitions"), 'o', "the definitions")
	for i, name := range ds.keys {
		plainName(name, "a definition key")
		x := ds.vals[i]
		what := fmt.Sprintf("the definition %q", name)
		members(x, what, false, "parameters", "sites", "root", "rules")
		f := &defn{name: name, sites: map[string]*node{}}
		if (x.get("root") == nil) == (x.get("rules") == nil) {
			refuse("%s must have either a root or rules", what)
		}
		for _, p := range shape(x.get("parameters"), 'a', what+", its parameters").vals {
			s := text(p, what+", a parameter")
			plainName(s, what+", a parameter")
			if s == "entry" {
				refuse("%s has a parameter with the reserved name entry", what)
			}
			for _, q := range f.params {
				if q == s {
					refuse("%s has the parameter %q twice", what, s)
				}
			}
			f.params = append(f.params, s)
		}
		ss := shape(x.get("sites"), 'o', what+", its sites")
		for k, occ := range ss.keys {
			plainName(occ, what+", a site key")
			if occ == "entry" {
				refuse("%s has a site with the reserved name entry", what)
			}
			for _, q := range f.params {
				if q == occ {
					refuse("%s has a parameter and a site with the name %q", what, q)
				}
			}
			f.order = append(f.order, occ)
			f.sites[occ] = decodeNode(ss.vals[k], name, occ)
		}
		if r := x.get("root"); r != nil {
			f.root = text(r, what+", its root")
		} else {
			f.ruled = true
			for _, r := range shape(x.get("rules"), 'a', what+", its rules").vals {
				members(r, "a rule of "+name, true, "patterns", "body")
				ru := rule{body: text(r.get("body"), "a rule's body")}
				for _, p := range shape(r.get("patterns"), 'a', "a rule's patterns").vals {
					ru.pats = append(ru.pats, decodePattern(p))
				}
				f.rules = append(f.rules, ru)
			}
		}
		d.defs[name] = f
		d.defOrder = append(d.defOrder, name)
	}
	d.entry = d.defs[en]
	if d.entry == nil {
		refuse("the entry %q is no definition", en)
	}
	if d.entry.ruled {
		refuse("the entry %q is defined by rules", en)
	}
	if len(d.entry.params) != 1 {
		refuse("the entry %q must have one parameter, not %d", en, len(d.entry.params))
	}
	for _, n := range d.defOrder {
		d.checkTree(d.defs[n])
	}
}

func decodePattern(j *J) *pattern {
	shape(j, 'a', "a pattern")
	if len(j.vals) == 2 && j.vals[0].k == 's' && j.vals[0].s == "var" {
		v := text(j.vals[1], "a pattern's variable")
		plainName(v, "a pattern's variable")
		return &pattern{isVar: true, v: v}
	}
	if len(j.vals) == 4 && j.vals[0].k == 's' && j.vals[0].s == "con" {
		p := &pattern{name: text(j.vals[1], "a pattern's choice"), alt: natural(j.vals[2], "a pattern's number")}
		ch := shape(j.vals[3], 'a', "a pattern's children").vals
		if len(ch) > 1 {
			refuse("a constructor pattern has %d children and may have one", len(ch))
		}
		if len(ch) == 1 {
			p.kid = decodePattern(ch[0])
		}
		return p
	}
	refuse("a pattern has no known form")
	return nil
}

func decodeNode(j *J, def, occ string) *node {
	n := &node{def: def, occ: occ}
	what := "the site " + def + "." + occ
	shape(j, 'a', what)
	if len(j.vals) == 0 {
		refuse("%s is empty", what)
	}
	n.op = text(j.vals[0], what+", its form")
	a := j.vals[1:]
	size := map[string]int{"local": 1, "literal": 1, "let": 2, "call": 2, "tuple": 1, "case": 3, "case_of": 4, "prim": 2, "length": 1, "get": 2}
	k, known := size[n.op]
	if !known {
		refuse("%s has the unknown form %q", what, n.op)
	}
	if len(a) != k {
		refuse("%s has %d parts after %q and must have %d", what, len(a), n.op, k)
	}
	list := func(x *J) {
		for _, e := range shape(x, 'a', what+", its children").vals {
			n.kids = append(n.kids, text(e, what+", a child"))
		}
	}
	switch n.op {
	case "local", "literal":
		n.name = text(a[0], what)
	case "let", "get", "length":
		for _, e := range a {
			n.kids = append(n.kids, text(e, what+", a child"))
		}
	case "call":
		n.name = text(a[0], what+", its target")
		list(a[1])
	case "tuple":
		list(a[0])
	case "case":
		n.name, n.alt = text(a[0], what+", its choice"), natural(a[1], what+", its number")
		n.kids = []string{text(a[2], what+", its payload")}
	case "case_of":
		n.kids = []string{text(a[0], what+", its subject")}
		n.name = text(a[1], what+", its choice")
		for _, b := range shape(a[2], 'a', what+", its branches").vals {
			if b.k != 'a' || len(b.vals) != 2 {
				refuse("%s has a branch that is no pair", what)
			}
			n.arms = append(n.arms, arm{natural(b.vals[0], what+", a branch number"), text(b.vals[1], what+", a branch body")})
		}
		if a[3].k != '0' {
			n.hasElse, n.els = true, text(a[3], what+", its else")
		}
	case "prim":
		n.op = text(a[0], what+", its operation")
		if n.op != "add" && n.op != "sub" && n.op != "compare" {
			refuse("%s has the unknown operation %q", what, n.op)
		}
		list(a[1])
		if len(n.kids) != 2 {
			refuse("%s has %d operands and must have two", what, len(n.kids))
		}
	}
	return n
}

func (d *doc) checkTree(f *defn) {
	seen := map[string]bool{}
	var walk func(occ string, scope []*binder)
	walk = func(occ string, scope []*binder) {
		n := f.sites[occ]
		if n == nil {
			refuse("%s names the site %q, which it doesn't have", f.name, occ)
		}
		if seen[occ] {
			refuse("the site %s.%s stands at two places", f.name, occ)
		}
		seen[occ] = true
		with := func(b *binder) []*binder { return append(scope[:len(scope):len(scope)], b) }
		switch n.op {
		case "local":
			var hit []*binder
			for _, b := range scope {
				if b.name == n.name {
					hit = append(hit, b)
				}
			}
			if len(hit) != 1 {
				refuse("the local %s.%s reads %q, which names %d binders in its scope", f.name, occ, n.name, len(hit))
			}
			n.b = hit[0]
		case "literal":
			if d.pool[n.name] == nil {
				refuse("the literal %s.%s names %q, which the pool doesn't have", f.name, occ, n.name)
			}
		case "call":
			t := d.defs[n.name]
			if t == nil {
				refuse("the call %s.%s names %q, which is no definition", f.name, occ, n.name)
			}
			if len(n.kids) == 0 {
				refuse("the call %s.%s has no argument", f.name, occ)
			}
			if len(n.kids) != len(t.params) {
				refuse("the call %s.%s has %d arguments and %s has %d parameters", f.name, occ, len(n.kids), n.name, len(t.params))
			}
		}
		switch n.op {
		case "let":
			walk(n.kids[0], scope)
			walk(n.kids[1], with(&binder{kind: 'l', name: f.name + "." + occ, occ: occ}))
		case "case_of":
			walk(n.kids[0], scope)
			for i, a := range n.arms {
				walk(a.body, with(&binder{kind: 'a', name: fmt.Sprintf("%s.%s.b%d", f.name, occ, i), occ: occ, idx: i}))
			}
			if n.hasElse {
				walk(n.els, scope)
			}
		case "add", "sub", "compare":
			walk(n.kids[0], scope)
			if n.kids[1] != n.kids[0] {
				walk(n.kids[1], scope)
			}
		default:
			for _, k := range n.kids {
				walk(k, scope)
			}
		}
	}
	if !f.ruled {
		var sc []*binder
		for i, p := range f.params {
			sc = append(sc, &binder{kind: 'p', name: f.name + "." + p, idx: i})
		}
		walk(f.root, sc)
	}
	for i, r := range f.rules {
		var sc []*binder
		had := map[string]bool{}
		for _, p := range r.pats {
			for ; p != nil; p = p.kid {
				if p.isVar && !had[p.v] {
					had[p.v] = true
					sc = append(sc, &binder{kind: 'r', name: fmt.Sprintf("%s.r%d.%s", f.name, i, p.v), occ: p.v})
				}
			}
		}
		walk(r.body, sc)
	}
	for _, o := range f.order {
		if !seen[o] {
			refuse("the site %s.%s stands on no path from a root or a rule's body", f.name, o)
		}
	}
}

// ---- grounds before entry

type ground struct {
	category, cause string
	locus           M
	extra           M
}

type resolution struct {
	missing, unclear bool
	count            *big.Int
}

func (d *doc) resolve(name string) resolution {
	var found *big.Int
	k := 0
	for n, c := range builtins {
		if n == name {
			k++
			found = big.NewInt(int64(c))
		}
	}
	for _, x := range d.decls {
		if x.name == name {
			k++
			found = x.count
		}
	}
	return resolution{k == 0, k > 1, found}
}

var builtins = map[string]int{"option": 2, "order": 3, "truth": 2}

const bound = 100000

func strs(l []string) L {
	r := L{}
	for _, s := range l {
		r = append(r, s)
	}
	return r
}

func (d *doc) own(e *entry) []string { // the causes that a stored case gives itself
	var r []string
	if e.kind == 'c' {
		q := d.resolve(e.choice)
		if q.missing || (!q.unclear && q.count.Cmp(e.count) != 0) {
			r = append(r, "choice-descriptor-outside-program")
		}
		if e.alt.Cmp(e.count) >= 0 {
			r = append(r, "root-case-number-out-of-range")
		}
	}
	return r
}

func (d *doc) grounds(linked bool) []ground {
	var gs []ground
	add := func(cat, cause string, locus, extra M) { gs = append(gs, ground{cat, cause, locus, extra}) }
	if d.gw == nil || d.gc == nil {
		add("configuration", "missing-required-grant", M{"kind": "export", "export": "b"}, nil)
	}
	if linked {
		l := M{"kind": "selection", "selection": L{d.selD, d.selO, d.selV}}
		if d.selV.Sign() == 0 {
			add("configuration", "visit-zero", l, nil)
		}
		switch d.siteKind(d.selD, d.selO) {
		case "unknown":
			add("configuration", "unknown-occurrence", l, nil)
		case "structural":
			add("admission", "structural-selection", l, nil)
		}
	}
	had := map[string]bool{}
	for i, x := range d.decls {
		l := M{"kind": "declaration", "declaration_position": i}
		if _, b := builtins[x.name]; b {
			add("admission", "built-in-choice-redeclared", l, M{"choice": x.name})
		}
		if had[x.name] {
			add("admission", "duplicate-choice-declaration", l, M{"choice": x.name})
		}
		had[x.name] = true
	}
	// roots: offered and literals share one bound of visits
	visits := 0
	root := func(r string, locus M) {
		var walk func(l string, path []string)
		walk = func(l string, path []string) {
			if visits++; visits > bound {
				refuse("the walk over the offered and literal roots passes %d visits", bound)
			}
			e := d.pool[l]
			path = append(path[:len(path):len(path)], l)
			for _, c := range d.own(e) {
				add("admission", c, locus, M{"alternative": e.alt, "catalogue_reference": l, "choice": e.choice, "count": e.count, "path": strs(path)})
			}
			for _, k := range e.kids {
				walk(k, path)
			}
		}
		walk(r, nil)
	}
	if l, ok := d.admit[d.handle]; ok {
		root(l, M{"kind": "input", "handle": d.handle, "reference": l})
	} else {
		add("admission", "unadmitted-handle", M{"kind": "handle", "admission_map": d.ctx.get("admission_map").s, "offered": L{d.handle}}, nil)
	}
	for _, dn := range d.defOrder {
		f := d.defs[dn]
		if f.ruled {
			if d.profile == "a3a-pair" {
				add("profile", "missing-operation-row", M{"kind": "definition", "definition": dn}, M{"operation": "rule-selection", "profile": d.profile})
			}
			if len(f.rules) == 0 {
				add("admission", "empty-rule-definition", M{"kind": "definition", "definition": dn}, nil)
			}
			for i, r := range f.rules {
				if len(r.pats) != len(f.params) {
					add("admission", "rule-head-arity", M{"kind": "rule-head", "definition": dn, "rule": i}, M{"expected": len(f.params), "observed": len(r.pats)})
				}
				seen := map[string]bool{}
				for k, p := range r.pats {
					for depth := 0; p != nil; p, depth = p.kid, depth+1 {
						l := M{"kind": "rule-head", "definition": dn, "rule": i, "parameter_position": k + 1, "payload_depth": depth}
						if p.isVar {
							if seen[p.v] {
								add("admission", "duplicate-pattern-variable", l, M{"variable": p.v})
							}
							seen[p.v] = true
							continue
						}
						q := d.resolve(p.name)
						if q.missing {
							add("admission", "undeclared-pattern-choice", l, M{"choice": p.name})
						} else if !q.unclear && p.alt.Cmp(q.count) >= 0 {
							add("admission", "pattern-alternative-out-of-range", l, M{"choice": p.name, "alternative": p.alt, "count": q.count})
						}
					}
				}
			}
		}
		for _, o := range f.order {
			n := f.sites[o]
			switch n.op {
			case "literal":
				root(n.name, M{"kind": "literal", "definition": dn, "occurrence": o, "reference": n.name, "site": dn + "." + o})
			case "case":
				q := d.resolve(n.name)
				l := M{"kind": "constructor", "definition": dn, "occurrence": o}
				if q.missing {
					add("admission", "undeclared-choice", l, M{"choice": n.name, "alternative": n.alt})
				} else if !q.unclear && n.alt.Cmp(q.count) >= 0 {
					add("admission", "case-number-out-of-range", l, M{"choice": n.name, "alternative": n.alt, "count": q.count})
				}
			case "case_of":
				l := M{"kind": "occurrence", "definition": dn, "occurrence": o}
				if d.profile == "a3a-pair" {
					add("profile", "missing-operation-row", l, M{"operation": "analysis", "profile": d.profile})
				}
				q := d.resolve(n.name)
				if q.missing {
					add("admission", "undeclared-analysis-choice", l, M{"choice": n.name})
				}
				clear := !q.missing && !q.unclear
				nums := map[string]bool{}
				good := 0
				for i, a := range n.arms {
					x := M{"choice": n.name, "position": i, "alternative": a.num}
					if clear {
						x["count"] = q.count
					}
					if nums[a.num.String()] {
						add("admission", "duplicate-branch-number", l, x)
					} else if clear && a.num.Cmp(q.count) < 0 {
						good++
					}
					nums[a.num.String()] = true
					if clear && a.num.Cmp(q.count) >= 0 {
						add("admission", "branch-number-out-of-range", l, x)
					}
				}
				if clear && !n.hasElse && q.count.Cmp(big.NewInt(int64(good))) > 0 {
					add("admission", "incomplete-case-coverage", l, nil)
				}
			}
		}
	}
	// reserved roots: labels once, grounds with their paths
	fresh := map[string]bool{}
	var under func(l string) int
	under = func(l string) int {
		e := d.pool[l]
		if fresh[l] {
			return e.grounds
		}
		fresh[l] = true
		if len(fresh) > bound {
			refuse("the walk over the reserved roots passes %d labels", bound)
		}
		g := len(d.own(e))
		for _, k := range e.kids {
			g = min(g+under(k), bound+1)
		}
		e.grounds = g
		return g
	}
	total := 0
	for _, r := range d.builtin {
		total += under(r)
		if total > bound {
			refuse("the grounds below the reserved roots pass %d", bound)
		}
	}
	if n := total + len(gs); n > 1 {
		refuse("%d separate grounds stand against this start, and only one could be reported", n)
	}
	if total == 1 {
		for _, r := range d.builtin {
			if d.pool[r].grounds == 1 {
				visits = 0
				root(r, M{"kind": "builtin", "reference": r})
			}
		}
	}
	return gs
}

// live gives the sites that a run could reach in f, as the screen sees them.
func (f *defn) live() []string {
	var out []string
	var walk func(o string)
	walk = func(o string) {
		out = append(out, o)
		n := f.sites[o]
		for _, k := range n.kids {
			walk(k)
		}
		for _, a := range n.arms {
			walk(a.body)
		}
		if n.hasElse {
			walk(n.els)
		}
	}
	if !f.ruled {
		walk(f.root)
	}
	for _, r := range f.rules {
		walk(r.body)
		if allVars(r) {
			break
		}
	}
	return out
}

func allVars(r rule) bool {
	for _, p := range r.pats {
		if !p.isVar {
			return false
		}
	}
	return true
}

func (d *doc) screen() {
	todo := []*defn{d.entry}
	seen := map[string]bool{d.entry.name: true}
	for len(todo) > 0 {
		f := todo[0]
		todo = todo[1:]
		for _, o := range f.live() {
			n := f.sites[o]
			switch n.op {
			case "call":
				if !seen[n.name] {
					seen[n.name] = true
					todo = append(todo, d.defs[n.name])
				}
			case "add", "sub", "compare", "length", "get":
				for _, k := range n.kids {
					m := f.sites[k]
					for m.op == "let" {
						m = f.sites[m.kids[1]]
					}
					if m.op == "case_of" {
						refuse("the operand %s.%s of %s.%s ends in the analysis %s.%s, which can't stand there", f.name, k, f.name, o, f.name, m.occ)
					}
				}
			}
		}
	}
}
