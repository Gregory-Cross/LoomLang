#!/usr/bin/env python3
"""Show how much is alive during a run: the peak, the step where it is reached and what it consists of.

usage: python3 alive.py START.json RECORD.jsonl [options]

It needs both. A record doesn't say where a let ends, so two programs can write the same record, byte for byte, and have different peaks
(alive/round.json and alive/waits.json: 3 and 99). It can't notice such a wrong start; keep the start with its record.

It follows the program along the record (editions 3 and 4) and counts
  values         digits and slots of the values that the run made and still holds
  open calls     1 for each call that has not returned, the entry included
  waiting names  1 for each name, operand and argument that a call keeps while it waits for another call
  this step      what the next step asks to add
Nothing here limits a run. The rules are a draft (dot/0563); three of them are open, and each has an option:
  --last-call keep|go|go-not-first   does a call of ANOTHER definition in last place keep its caller? (draft: keep)
  --unread    keep|drop|never        does a name that nobody will read again keep its value?          (draft: keep;
                                     never: only a name that nothing reads at all lets go)
  --waiting   count|free             do the places kept by waiting calls count?                       (draft: count)
Output: --json one line; --table every step; --picture the course as text; --svg FILE the course as a drawing;
  --title TEXT and --says TEXT for the drawing, --beside adds the course with --last-call go as a line; --limit L the first step that a limit L would refuse."""
import argparse, json, sys
if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)      # numbers of any size

class Misfit(Exception): pass
def need(ok, why):
    if not ok: raise Misfit(why)
def formed(r): return isinstance(r, list) and r[0] == "formed"
NONE = ["none", "as an analysis gives it"]                                     # the start decides its name (E4-c); it weighs nothing under any
def same(told, mine): return told == mine or mine is NONE and not formed(told)

def lines(path):
    """The lines of a record, one at a time; a last line that was cut off ends it."""
    with open(path, encoding="utf-8") as f:
        for n, text in enumerate(f, 1):
            try: x = json.loads(text)
            except ValueError:
                need(not text.endswith("\n"), f"line {n} is no JSON"); return
            x["#"] = n
            yield x

class Program:
    def __init__(self, start):
        self.start, self.defs = start, start["program"]["definitions"]
        self.pool, self.seen = start["pool"], {}
    def children(self, d, s):
        """The priced or structural parts of a site, in the order in which they are evaluated."""
        n = self.defs[d]["sites"][s]; k = n[0]
        if k in ("local", "literal"): return []
        if k in ("call", "prim"): return list(n[2])
        if k == "tuple": return list(n[1])
        if k == "case": return [n[3]]
        if k == "length": return [n[1]]
        if k == "get": return [n[1], n[2]]
        if k == "let": return [n[1], n[2]]
        if k == "case_of": return [n[1]] + [b for _, b in n[3]] + ([n[4]] if n[4] is not None else [])
        raise Misfit(f"{d}.{s}: unknown expression {k}")
    def reads(self, d, s):
        """The names that some local under this site reads (for --unread drop)."""
        got, todo = self.seen, [(d, s)]
        while todo:
            x = todo[-1]
            if x in got: todo.pop(); continue
            n, kids = self.defs[d]["sites"][x[1]], [(d, c) for c in self.children(*x)]
            left = [c for c in kids if c not in got]
            if left: todo += left; continue
            got[x] = frozenset([n[1]] if n[0] == "local" else []).union(*(got[c] for c in kids)); todo.pop()
        return got[d, s]

class Frame:
    def __init__(self, definition, first): self.d, self.first, self.names, self.conts, self.waits, self.kept = definition, first, {}, [], 0, 0
    def places(self): return len(self.names) + self.waits

class Walk:
    """Follows the program along the lines of the record. `rows` gets one tuple for each step."""
    def __init__(self, start, record, last="keep", unread="keep", waiting="count", stop_at=None):
        need(start["context"]["descriptors"]["profile"] in ("a3a-pair", "a3b-pair", "a4-pair"), "only editions 3 and 4 are read here")
        self.p, self.last, self.unread, self.count, self.stop_at = Program(start), last, unread, waiting == "count", stop_at
        self.it, self.ahead = iter(record), None
        self.size, self.slots, self.owners, self.made = {}, {}, {}, {}                      # of the formed values alive
        self.values = self.calls = self.kept = 0
        self.frames, self.rows, self.snapshot, self.ending = [], [], None, None
    # -- the owners of formed values
    def own(self, r):
        if formed(r): need(r[1] in self.size, f"value {r[1]} is used after its end"); self.owners[r[1]] += 1
    def free(self, r):
        todo = [r]
        while todo:
            r = todo.pop()
            if not formed(r): continue
            k = r[1]; self.owners[k] -= 1
            if self.owners[k] == 0:
                self.values -= self.size.pop(k); todo += self.slots.pop(k); del self.owners[k], self.made[k]
    def make(self, r, size, slots, site):
        need(formed(r) and r[1] not in self.size, "a formed value without a new number")
        self.size[r[1]], self.slots[r[1]], self.owners[r[1]], self.made[r[1]] = size, slots, 0, site; self.values += size
        for s in slots: self.own(s)
    def bind(self, f, name, r): need(name not in f.names, f"{name} is bound twice"); f.names[name] = r; self.own(r)
    def end(self, f, name):
        if name in f.names: self.free(f.names.pop(name))
        else: need(self.unread != "keep", f"{name} is not bound")
    def sweep(self, f, now=None, new=()):
        """With --unread drop: let go of each name that no part still to come can read. With never: of each new name that its scope never reads."""
        if self.unread == "keep": return
        if self.unread == "never":
            for name in new:
                if name not in self.p.reads(f.d, now): self.end(f, name)
            return
        live = set(self.p.reads(f.d, now)) if now is not None else set()
        for c in f.conts:
            if c[0] == "parts":
                for s in c[2][len(c[3]) + 1:]: live |= self.p.reads(f.d, s)
            elif c[0] in ("let", "choice"):
                for s in self.p.children(f.d, c[1])[1:]: live |= self.p.reads(f.d, s)
        for name in [n for n in f.names if n not in live]: self.end(f, name)
    # -- the lines of the record
    def line(self):
        x = self.ahead if self.ahead is not None else next(self.it, None); self.ahead = None; return x
    def structure(self, what, d, s):
        x = self.line()
        if x is None: self.ending = "broken off"; return None
        need(x.get("transition") == what and x["definition"] == d and x["occurrence"] == s, f"line {x['#']}: {what} of {d}.{s} was expected"); return x
    def event(self, d, s, kind, ask):
        """One priced step. Returns what it published, or None if the run ended here."""
        x = self.line()
        if x is None: self.ending = "broken off"; return None
        need(x["kind"] == "private-event" and (x["definition"], x["occurrence"], x["event"]) == (d, s, kind), f"line {x['#']}: step {kind} of {d}.{s} was expected")
        done = [f for f in x["fragments"] if f["phase"] == "Commit"]
        need(not done or "interned" not in done[0]["publication"], "a record of edition 1 or 2")
        passed = any(f["phase"] == "FullHold" for f in x["fragments"])                    # the check of the limit stands just before the full hold
        if ask is None: ask = x["requested"][1] if passed else 0
        held = (self.values, self.calls, self.kept if self.count else 0)
        self.rows.append((*held, ask if passed else 0, x["site"], kind, passed, x["#"]))
        if len(self.rows) == self.stop_at: self.look(ask)
        if done and "stop" not in x["terminal"]: return x, done[0]["publication"]
        self.ending = "stopped"; return None
    def look(self, ask):
        """What the peak consists of, by the places where it was made or is kept."""
        def tally(items):
            t = {}
            for k, v in items: n = t.setdefault(k, [0, 0]); n[0] += 1; n[1] += v
            return sorted(([k, *v] for k, v in t.items()), key=lambda r: (-r[2], r[0]))
        names = []
        for f in self.frames[:-1]:
            names += [(n, 1) for n in f.names]
            for c in f.conts:
                if c[0] == "parts": names += [(f"{f.d}.{c[1]}, part {k}", 1) for k in range(1, len(c[3]) + 1)]
        need(not self.count or len(names) == self.kept, "the parts do not add up")
        self.snapshot = {"values": tally((self.made[k], self.size[k]) for k in self.size), "calls": tally((f.d, 1) for f in self.frames),
                         "waiting": tally(names) if self.count else []}
    # -- the run
    def run(self):
        p, start = self.p, self.p.start
        d = start["program"]["entry"]
        x = self.line()
        if x is None: self.ending = "broken off"; return self
        if x["kind"] == "pre-entry": self.ending = "refused before the run"; return self
        self.ahead = x; got = self.event(d, "entry", "entry", 1)
        if got:
            self.calls = 1; f = Frame(d, True); self.frames.append(f)
            for b in got[1]["bindings"]: self.bind(f, b["binder"], b["reference"])
            self.sweep(f, p.defs[d]["root"], list(f.names)); self.steps(p.defs[d]["root"])
        for x in iter(self.line, None):
            if x["kind"] == "public-projection":
                pr = x["projection"]; self.ending = "result" if "result" in pr else "no rule fits" if "failure" in pr else "stopped: " + (pr["stop"].get("axis") or pr["stop"].get("cause", ""))
                need(next(self.it, None) is None, "lines after the ending"); return self
            else: need(self.ending and x.get("transition") in ("analysis-subject-cut", "rule-selection"), f"line {x['#']}: nothing more was expected")
        self.ending = "broken off"; return self                 # every whole record has its line public-projection
    def steps(self, site):
        p, back = self.p, None                                   # site: go into it. back: it gave this value, held by `own`
        while True:
            f = self.frames[-1]; d = f.d
            if site is not None:
                n = p.defs[d]["sites"][site]; k = n[0]
                if k in ("local", "literal"):
                    got = self.event(d, site, k, 0)
                    if not got: return
                    back = got[1]["reference"]
                    if k == "local": need(n[1] in f.names and same(back, f.names[n[1]]), f"line {got[0]['#']}: {n[1]} has another value")
                    self.own(back); site = None; self.sweep(f)
                elif k == "let": f.conts.append(("let", site)); site = n[1]
                elif k == "case_of":
                    if not self.structure("analysis-enter", d, site): return
                    f.conts.append(("choice", site)); site = n[1]
                else:
                    kids = p.children(d, site); f.conts.append(("parts", site, kids, []))
                    if kids: site = kids[0]
                    else:
                        got = self.event(d, site, k, None)
                        if not got: return
                        f.conts.pop(); back = self.publish(got, d, site); site = None
                continue
            if not f.conts:                                      # the call returns
                for b in list(f.names): self.end(f, b)
                self.frames.pop(); self.calls -= 1
                if not self.frames: self.free(back); need((self.values, self.calls, self.kept) == (0, 0, 0), "something is left at the end"); return
                self.kept -= self.frames[-1].kept; self.frames[-1].kept = 0; continue
            c = f.conts[-1]
            if c[0] == "end": f.conts.pop(); self.end(f, c[1]); continue
            if c[0] == "let":
                x = self.structure("let-extension", d, c[1])
                if not x: return
                need(same(x["reference"], back), f"line {x['#']}: another value"); f.conts[-1] = ("end", x["binder"])
                self.bind(f, x["binder"], back); self.free(back); site = p.defs[d]["sites"][c[1]][2]; self.sweep(f, site, [x["binder"]]); continue
            if c[0] == "choice":
                x = self.structure("analysis-select", d, c[1])
                if not x: return
                need(same(x["subject_reference"], back), f"line {x['#']}: another subject"); f.conts.pop()
                site, back = self.choose(f, x, c[1], back); continue
            c[3].append(back); f.waits += 1                      # one more part has its value and waits
            if len(c[3]) < len(c[2]): site = c[2][len(c[3])]; continue
            n = p.defs[d]["sites"][c[1]]
            if n[0] == "call":
                site = self.call(f, c, n)
                if site is None: return
                continue
            got = self.event(d, c[1], n[1] if n[0] == "prim" else n[0], None)
            if not got: return
            f.conts.pop(); back = self.publish(got, d, c[1]); f.waits -= len(c[3])
            for r in c[3]: self.free(r)
    def publish(self, got, d, s):
        """Enter what the step formed. The result is owned once, on its way to its next place."""
        x, pub = got; r, cost = pub["reference"], x["event_debit"][1]
        if cost:
            for q in pub.get("natural_stages", []): self.make(q["reference"], q["width"], [], f"{d}.{s}"); cost -= q["width"]
            slots = pub.get("slots", []); need(cost == (len(slots) + 1 if "header" in pub else pub.get("width", cost)), f"line {x['#']}: the price does not fit the value")
            self.make(r, cost, slots, f"{d}.{s}")
        self.own(r); return r
    def choose(self, f, x, s, back):
        """The branch that the record names; its name owns the content before the case lets go."""
        n = self.p.defs[f.d]["sites"][s]; sel = x["selection"]; h = x.get("subject_header") or {}
        if h.get("choice") == n[2]:
            for i, (j, body) in enumerate(n[3]):
                if j == h["alternative"]:
                    need(sel["body"]["occurrence"] == body, f"line {x['#']}: another branch"); name = f"{f.d}.{s}.b{i}"
                    if name in f.names: name += "'"             # a variable of a rule can have the same name; then nothing in this branch may read it
                    self.bind(f, name, next(a["obtained_reference"] for a in x["accesses"] if "obtained_reference" in a))
                    f.conts.append(("end", name)); self.free(back); self.sweep(f, body, [name]); return body, None
            need(n[4] is not None and sel["body"]["occurrence"] == n[4], f"line {x['#']}: another branch"); self.free(back); self.sweep(f, n[4]); return n[4], None
        need("body" not in sel, f"line {x['#']}: a branch for a subject of another kind"); self.free(back); self.sweep(f); return None, NONE
    def call(self, f, c, n):
        """A call: a jump, an open call, or (with --last-call go) one that lets its caller go."""
        p, d, target, args = self.p, f.d, n[1], c[3]
        last = all(k[0] == "end" for k in f.conts[:-1])
        moves = last and (target == d or self.last == "go" or self.last == "go-not-first" and not f.first)
        keeps = f.places() - len(args)
        got = self.event(d, c[1], "call", 0 if moves else 1 + (keeps if self.count else 0))
        if not got: return None
        x, pub = got; f.conts.pop(); f.waits -= len(args)
        if moves:
            for b in list(f.names): self.end(f, b)
            g = Frame(target, f.first); self.frames[-1] = g
        else: f.kept = keeps; self.kept += keeps; self.calls += 1; g = Frame(target, False); self.frames.append(g)
        need(len(pub["bindings"]) == len(args) and all(same(b["reference"], r) for b, r in zip(pub["bindings"], args)), f"line {x['#']}: other arguments")
        for b in pub["bindings"]: self.bind(g, b["binder"], b["reference"])
        for r in args: self.free(r)
        if "rules" not in p.defs[target]: body = p.defs[target]["root"]
        else:
            y = self.structure("rule-selection", d, c[1])
            if not y: return None
            if y["selection"] != "matched": self.ending = "no rule fits"; return None
            for b in y["selected"]["substitution"]: self.bind(g, b["binder"], b["reference"])
            body = p.defs[target]["rules"][y["selected"]["rule"]]["body"]
            need(y["selected"]["body"]["occurrence"] == body, f"line {y['#']}: another rule")
        self.sweep(g, body, list(g.names)); return body

def measure(start, path, **o):
    """Two passes: the first finds the peak, the second looks at it."""
    w = Walk(start, lines(path), **o).run()
    best, at = 0, 0
    for i, r in enumerate(w.rows, 1):
        if r[6] and r[3] and sum(r[:4]) > best: best, at = sum(r[:4]), i
    if at: w.snapshot = Walk(start, lines(path), stop_at=at, **o).run().snapshot
    v = w.rows[at - 1] if at else (0, 0, 0, 0, None, None)
    return {"peak": best, "step": at, "site": v[4], "event": v[5], "values": v[0], "calls": v[1], "waiting": v[2], "asked": v[3], "steps": len(w.rows), "ending": w.ending}, w

COLOURS = ("#257de0", "#f47230", "#00b894", "#f2a600")
PARTS = ("values", "open calls", "waiting names", "this step")
def picture(rows, wide=64, high=12):
    """The course as text. A column is one or more steps and shows the greatest of them, a letter for each part."""
    n = len(rows); wide = min(wide, n); top = max(sum(r[:4]) for r in rows) or 1; cols = []
    for c in range(wide): cols.append(max(rows[c * n // wide:max(c * n // wide + 1, (c + 1) * n // wide)], key=lambda r: sum(r[:4])))
    out, high = [], min(high, top)
    for h in range(high, 0, -1):
        t = "".join(next((l for l, e in zip("vcw+", (r[0], r[0] + r[1], sum(r[:3]), sum(r[:4]))) if e * high * 2 >= (2 * h - 1) * top), " ") for r in cols)
        out.append(f"{-(-top * h // high) if h in (high, 1 + high // 2) else '':>8} |{t}".rstrip())
    peak = next(i for i, r in enumerate(cols) if sum(r[:4]) == top)
    return "\n".join(out + [f"{'0':>8} +{'-' * wide}", " " * 10 + " " * peak + "^ the peak", f"          step 1 to {n};  a count, not bytes: v values, c open calls, w waiting names, + asked by the step"])

def drawing(m, rows, title, says, beside=None):
    """The course as an SVG: four bands, one on the other, the peak marked."""
    from html import escape
    from textwrap import wrap
    n, top, x0, y0, wide, high = len(rows), m["peak"], 60, 112, 680, 260
    cols = [max(rows[c * n // k:(c + 1) * n // k], key=lambda r: sum(r[:4])) for k in [min(n, wide // 2)] for c in range(k)]; step = wide / len(cols)
    y = lambda v: y0 + high - v * high / top
    text = lambda x, h, s, size=13, ink="#666666", at="start", more="": f'<text x="{x:.1f}" y="{h:.1f}" font-size="{size}" fill="{ink}" text-anchor="{at}"{more}>{escape(s)}</text>'
    says = wrap(says, 104); low = y0 + high + (24 if beside else 0); tall = low + 60 + 19 * len(says)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 770 {tall}" font-family="system-ui,sans-serif" role="img"><title>{escape(title)}: peak {top} at step {m["step"]}</title>', f'<rect width="770" height="{tall}" fill="#ffffff"/>', text(20, 28, title, 17, "#191919", more=' font-weight="600"'),
           text(20, 48, "Height: how much is held at that step. A count of things, not bytes. Each picture has its own scale.", 12)]
    at = 20
    for name, ink in zip(("digits and list places still held", "unfinished calls", "names kept by calls that wait", "extra for this step"), COLOURS): out += [f'<rect x="{at}" y="64" width="11" height="11" rx="2" fill="{ink}"/>', text(at + 16, 74, name, 12)]; at += 38 + 6.1 * len(name)
    for v in sorted({0, top // 2, top}): out += [f'<path d="M{x0} {y(v):.1f}H{x0 + wide}" stroke="{"#c2c2c2" if v == 0 else "#e7e7e7"}"/>', text(x0 - 8, y(v) + 4, str(v), 12, at="end")]
    for k, ink in enumerate(COLOURS):
        up = "".join(f"H{x0 + i * step:.1f}V{y(sum(r[:k + 1])):.1f}" for i, r in enumerate(cols)); down = "".join(f"H{x0 + (i + 1) * step:.1f}V{y(sum(r[:k])):.1f}" for i, r in reversed(list(enumerate(cols))))
        out.append(f'<path d="M{x0} {y(0):.1f}{up}H{x0 + wide}{down}Z" fill="{ink}"/>')
    if beside:                                                   # the same run under the other rule for a call in last place, step for step
        k = len(cols); other = [max(sum(r[:4]) for r in beside[c * n // k:(c + 1) * n // k]) for c in range(k)]
        out += [f'<path d="M{x0} {y(0):.1f}' + "".join(f"H{x0 + i * step:.1f}V{y(v):.1f}" for i, v in enumerate(other)) + f'H{x0 + wide}" fill="none" stroke="#ffffff" stroke-width="4"/>',
                f'<path d="M{x0} {y(0):.1f}' + "".join(f"H{x0 + i * step:.1f}V{y(v):.1f}" for i, v in enumerate(other)) + f'H{x0 + wide}" fill="none" stroke="#191919" stroke-width="1.5"/>',
                f'<path d="M20 {y0 + high + 40}h22" stroke="#191919" stroke-width="1.5"/>', text(48, y0 + high + 44, f"the same run if a call that only hands over is let go: peak {max(other)}", 12)]
    i = next(i for i, r in enumerate(cols) if sum(r[:4]) == top); px = x0 + (i + .5) * step; side = "start" if px < 420 else "end"
    out += [f'<path d="M{px:.1f} {y0 - 5}l-5 -8h10z" fill="#191919"/>', text(px + (10 if side == "start" else -10), y0 - 7, f'peak {top}, at step {m["step"]}', 13, "#191919", side, ' font-weight="600"')]
    out += [text(x0, y0 + high + 18, "step 1", 12), text(x0 + wide, y0 + high + 18, f"step {n}", 12, at="end")] + [text(20, low + 48 + 19 * i, s, 14, "#191919") for i, s in enumerate(says)]
    return "\n".join(out + ["</svg>", ""])

def main():
    a = argparse.ArgumentParser(usage=__doc__.split("usage: ")[1].split("\n")[0], add_help=False)
    a.add_argument("start", nargs="?"); a.add_argument("record", nargs="?"); a.add_argument("-h", "--help", action="store_true")
    a.add_argument("--last-call", choices=("keep", "go", "go-not-first"), default="keep"); a.add_argument("--unread", choices=("keep", "drop", "never"), default="keep"); a.add_argument("--waiting", choices=("count", "free"), default="count")
    for o in ("--json", "--table", "--picture"): a.add_argument(o, action="store_true")
    a.add_argument("--svg"); a.add_argument("--beside", action="store_true"); a.add_argument("--title", default=""); a.add_argument("--says", default=""); a.add_argument("--limit", type=int)
    o = a.parse_args()
    if o.help or not o.start: print(__doc__); sys.exit(0 if o.help else 2)
    if not o.record: sys.exit("It needs two files, the start and its record: START.json RECORD.jsonl. The one can't be worked out from the other; --help says why.")
    try:
        start = json.load(open(o.start, encoding="utf-8")); m, w = measure(start, o.record, last=o.last_call, unread=o.unread, waiting=o.waiting)
    except Misfit as e: sys.exit(f"The record does not fit the start: {e}")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, StopIteration) as e: sys.exit(f"cannot read them: {type(e).__name__} {e}")
    if o.json: print(json.dumps(m, separators=(",", ":"))); return
    if o.table:
        print(f"{'step':>5}  {'site':<24} {'does':<8} {'values':>7} {'calls':>6} {'names':>6} {'asks':>5} {'sum':>7}")
        for i, r in enumerate(w.rows, 1): print(f"{i:>5}  {r[4]:<24} {r[5]:<8} {r[0]:>7} {r[1]:>6} {r[2]:>6} {r[3]:>5} {sum(r[:4]):>7}{'  <- peak' if i == m['step'] else ''}{'' if r[6] else '  refused or stopped'}")
    if not m["step"]: print(f"Nothing was alive: {m['ending']}."); return
    print(f"Peak: {m['peak']}, at step {m['step']} of {m['steps']} ({m['event']} at {m['site']}). The run ended: {m['ending']}." + ("" if m['ending'] == "result" else " So this is the peak up to where it ended; a run that goes on may need more."))
    for name, k, what in zip(PARTS, ("values", "calls", "waiting", "asked"), ("made at", "of", "", "")):
        s = w.snapshot.get(k, []) if what or k == "waiting" else []
        print(f"  {m[k]:>7}  {name:<14}" + ("; ".join(f"{t[2]}: {what + ' ' if what else ''}{t[0]}" + (f" ({t[1]}x)" if t[1] > 1 else "") for t in s[:4]) + ("; ..." if len(s) > 4 else "")))
    print("This holds for this start: another program can write the same record and have another peak. No edition limits it yet.")
    if o.limit is not None:
        hit = next((i for i, r in enumerate(w.rows, 1) if r[6] and r[3] and sum(r[:4]) > o.limit), None)
        print(f"A limit of {o.limit} would " + (f"stop it at step {hit} ({w.rows[hit - 1][4]}), which needs {sum(w.rows[hit - 1][:4])}." if hit else "not be noticed."))
    if o.picture: print(picture(w.rows))
    if o.svg:
        with open(o.svg, "w", encoding="utf-8") as f: f.write(drawing(m, w.rows, o.title or start["start"], o.says, Walk(start, lines(o.record), last="go").run().rows if o.beside else None))

if __name__ == "__main__": main()
