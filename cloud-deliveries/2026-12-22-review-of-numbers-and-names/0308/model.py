"""An evaluator of edition 3 written from its pages; shares no code with the author or the reference (parts of which its writer had read), and its comparison with the reference records.
python3 -B model.py REF BANK_DIR REPO [plant]      BANK_DIR: the folders of 0281 and 0282; REPO: LoomLang at feefe95
Compared per run (linked-exact): the projection; and line by line each event (site, visit, activation, request, debit, balance after, commit, reference,
reused, arguments' payments), let, analysis and matcher line. Starts with a schedule or a ground before entry are left out of the edition's own files.
plant = tuple, names, heads: a wrong price, counter or matcher line in this file; the comparison must report it. Bound: 100,000 events a run."""
import glob, json, subprocess, sys, threading
from collections import Counter
PLANT = ""
class Stop(Exception): pass
class Fail(Exception): pass
class Refused(Exception): pass
def bits(n): return max(1, n.bit_length())
def h(v): return bits(v) if type(v) is int else 1          # a value is a natural, ("t", values...) or ("c", choice, number, value)
EMPTY = ("t",); NONE = ("c", ("option", 2), 0, EMPTY)
def show(v, top=False):
    if type(v) is int: return v if top else str(v)
    return "⟨" + ",".join(map(show, v[1:])) + "⟩" if v[0] == "t" else "%s.%d(%s)" % (v[1][0], v[2], show(v[3]))
class Run:
    def __init__(s, d):
        s.d = d; s.defs = d["program"]["definitions"]; s.W, s.C = d["grant"]["W"], d["grant"]["C"]; s.lines = []; s.n = 0; s.acts = 0
        s.visits = Counter(); s.sample = None; s.names = {}; s.formed = 0; s.val = {}
        s.choices = dict([("option", 2), ("order", 3), ("truth", 2)] + [tuple(x) for x in (d["declarations"].items() if type(d["declarations"]) is dict else d["declarations"])])
        roots = [d["admissions"][h] for h in d["offered"]] + [n[1] for f in s.defs.values() for n in f["sites"].values() if n[0] == "literal"] + d["builtin_pool"]
        for l, e in d["pool"].items():
            if s.value(l) == 0 and type(s.value(l)) is int: s.names[0] = ("canonical", "natural-zero")
            elif type(s.value(l)) is int: s.names[s.value(l)] = l
        def root(l):
            v, e = s.value(l), d["pool"][l]; s.names.setdefault(v, l)
            if type(e) is list and e[0] != "natural":
                for c in (e[1] if e[0] == "tuple" else [e[4]]): root(c)
        for l in roots: root(l)
        s.names.setdefault(EMPTY, ("builtin", "empty-tuple")); s.names.setdefault(NONE, ("builtin", "none"))
    def value(s, l):
        if l not in s.val:
            e = s.d["pool"][l]
            s.val[l] = e if type(e) is int else int(e[2][::-1], 2) if e[0] == "natural" and type(e[2]) is str else sum(b << i for i, b in enumerate(e[2])) \
                if e[0] == "natural" else ("t",) + tuple(s.value(x) for x in e[1]) if e[0] == "tuple" else ("c", (e[1], e[2]), e[3], s.value(e[4]))
        return s.val[l]
    def screen(s):
        seen, todo = set(), [s.d["program"]["entry"]]
        while todo:
            f = todo.pop()
            if f in seen: continue
            seen.add(f); D = s.defs[f]; S = D["sites"]
            live = [D["root"]] if "root" in D else []
            for r in D.get("rules", []):
                live.append(r["body"])
                if all(p[0] == "var" for p in r["patterns"]): break
            done = set()
            while live:
                x = live.pop()
                if x in done: continue
                done.add(x); n = S[x]; k = n[0]
                kids = {"local": [], "literal": [], "let": n[1:3], "call": n[2] if k == "call" else [], "tuple": n[1] if k == "tuple" else [], "case": n[3:4],
                        "case_of": [n[1]] + [b for _, b in n[3]] + ([n[4]] if n[4] else []) if k == "case_of" else [], "prim": n[2] if k == "prim" else [], "length": n[1:2], "get": n[1:3]}[k]
                live += kids
                if k == "call": todo.append(n[1])
                if k in ("prim", "length", "get"):
                    for c in kids:
                        while S[c][0] == "let": c = S[c][2]
                        if S[c][0] == "case_of": raise Refused(f + "." + c)
    def event(s, f, site, act, w, build, exact=True, visit=None, args=None):
        """build() -> (value, made) gives the result; its construction is c. exact: false for add and sub, whose size is asked after the work."""
        v, kind, c = build(); key = f + "." + site
        s.visits[key] += 1; n = s.visits[key]; s.visit = n
        if s.n > 100000: raise RuntimeError("capped")
        short = "work" if w > s.W else "construction" if c > s.C else None
        line = ["E", key, n, act, [w, c if exact or short != "work" else None], None if short else [w, c]]
        if not short: s.W -= w; s.C -= c; s.n += 1
        ref = hit = None
        if not short and kind:
            hit = v in s.names; 
            if not hit: s.formed += 1; s.names[v] = ("formed", s.formed)
        if hit and PLANT == "names": s.formed += 1
        if not short and v is not None: ref = s.names[v]
        s.lines.append(line + [[s.W, s.C], None if short else s.n, ref if site != "entry" else None, hit, args])
        if not short and [f, site, n] == s.d["selection"]: s.sample = ([w, c], [s.W, s.C])
        if short: raise Stop(short)
        return v, s.n
    def match(s, p, v, depth, bound):
        if p[0] == "var": bound.append((p[1], v)); return None
        if type(v) is int or v[0] == "t": return depth, "non-case"
        if v[1] != (p[1], s.choices[p[1]]) or v[2] != p[2]: return depth, "different-tag"
        if not p[3]: return None if v[3] == EMPTY else (depth + 1, "non-empty-payload")
        return s.match(p[3][0], v[3], depth + 1, bound)
    def eval(s, f, x, act, env):
        """-> value, number of the payment that supplies it, whether it is a bare none"""
        n = s.defs[f]["sites"][x]; k = n[0]; ev = lambda c, e=env: s.eval(f, c, act, e); key = f + "." + x
        if k == "local": return s.event(f, x, act, 1, lambda: (env[n[1]], 0, 0)) + (False,)
        if k == "literal": return s.event(f, x, act, 1, lambda: (s.value(n[1]), 0, 0)) + (False,)
        if k == "let":
            v, p, o = ev(n[1]); s.lines.append(["L", key, act, s.names[v], s.n, None if o else p]); return ev(n[2], {**env, key: v})
        if k in ("tuple", "case"):
            vs = [ev(c)[0] for c in (n[1] if k == "tuple" else n[3:4])]; j = len(vs)
            if k == "tuple": return s.event(f, x, act, sum(map(h, vs)) + j + 1, lambda: (("t",) + tuple(vs), 1, j + 1 - (PLANT == "tuple"))) + (False,)
            return s.event(f, x, act, h(vs[0]) + 2, lambda: (("c", (n[1], s.choices[n[1]]), n[2], vs[0]), 1, 2)) + (False,)
        if k == "length":
            t = ev(n[1])[0]
            if type(t) is tuple and t[0] == "t": j = len(t) - 1; return s.event(f, x, act, 1 + bits(j), lambda: (j, 1, bits(j))) + (False,)
            return s.event(f, x, act, h(t) + 1, lambda: (NONE, 0, 0)) + (False,)
        if k == "get":
            t = ev(n[1])[0]; i = ev(n[2])[0]; tup = type(t) is tuple and t[0] == "t"
            r = t[i + 1] if tup and type(i) is int and i < len(t) - 1 else NONE
            return s.event(f, x, act, h(t) + h(i) + 1, lambda: (r, 0, 0)) + (False,)
        if k == "prim":
            a = ev(n[2][0])[0]; b = ev(n[2][1])[0]; A, B = h(a), h(b); m = max(A, B); p = bits(2 * (A + B + 2))
            if type(a) is not int or type(b) is not int: return s.event(f, x, act, A + B + 1, lambda: (NONE, 0, 0)) + (False,)
            if n[1] == "compare": return s.event(f, x, act, A + B + 4 + 4 * p + (2 * m if A == B else 0), lambda: (("c", ("order", 3), (a > b) + (a >= b), EMPTY), 1, 2)) + (False,)
            r, w = (a + b, m + 1) if n[1] == "add" else (max(a - b, 0), A)
            one = (A == B >= 2) if n[1] == "add" else (A < B or A == B <= 2 or A == 1)     # only one width possible
            return s.event(f, x, act, A + B + w + 4 * p + 2 * (m + 1), lambda: (r, 1, bits(r)), exact=one) + (False,)
        if k == "case_of":
            s.visits["?" + key] += 1; n_ = s.visits["?" + key]; s.lines.append(["enter", key, act, n_, s.n]); head = [key, act, n_]
            s.open.append(head)
            v, p, o = ev(n[1]); s.open.pop()
            if type(v) is tuple and v[0] == "c" and v[1] == (n[2], s.choices[n[2]]):
                for pos, (num, body) in enumerate(n[3]):
                    if num == v[2]:
                        s.lines.append(["select"] + head + ["branch", pos, s.names[v]]); return ev(body, {**env, "%s.b%d" % (key, pos): v[3]})
                s.lines.append(["select"] + head + ["else", None, s.names[v]]); return ev(n[4])
            s.lines.append(["select"] + head + ["Q-CaseNone", None, s.names[v]]); return NONE, p, True
        assert k == "call"; got = [ev(c) for c in n[2]]; D = s.defs[n[1]]; vs = [g[0] for g in got]; args = [g[1] for g in got]
        try: _, me = s.event(f, x, act, 1, lambda: (None, 0, 0), args=args)
        except Stop:
            if "rules" in D: s.lines.append(["M", key, act, s.visit, n[1], "unreached"])
            raise
        visit = s.visit; s.acts += 1; new = s.acts
        if "root" in D: return s.eval(n[1], D["root"], new, {n[1] + "." + p: v for p, v in zip(D["parameters"], vs)})[0], me, False
        rejected = []
        for r, rule in enumerate(D["rules"]):
            bound = []; bad = None
            for pos, (p, v) in enumerate(zip(rule["patterns"], vs), 1):
                bad = s.match(p, v, 0, bound)
                if bad: PLANT == "heads" or rejected.append([r, pos, bad[0], bad[1], [[x, s.names[v]] for x, v in bound]]); break
            if not bad:
                s.lines.append(["M", key, act, visit, n[1], "matched", new, rejected, r, [[x, s.names[v]] for x, v in bound]])
                return s.eval(n[1], rule["body"], new, {"%s.r%d.%s" % (n[1], r, x): v for x, v in bound})[0], me, False
        s.lines.append(["M", key, act, visit, n[1], "unmatched", new, rejected, [s.names[v] for v in vs]])
        raise Fail(n[1], vs)
    def go(s):
        try: s.screen()
        except Refused as e: return None
        s.open = []; e = s.d["program"]["entry"]; D = s.defs[e]; v = s.value(s.d["admissions"][s.d["offered"][0]]); s.acts = 1
        try:
            s.event(e, "entry", None, 1, lambda: (None, 0, 0))
            out = {"result": show(s.eval(e, D["root"], 1, {e + "." + D["parameters"][0]: v})[0], True)}
        except Stop as x:
            out = {"stop": {"axis": x.args[0]}}; s.lines += [["cut"] + o for o in reversed(s.open)]
        except Fail as x: out = {"failure": {"held": [], "payload": {"definition": x.args[0], "arguments": [show(v, True) for v in x.args[1]]}}}
        q, a = s.sample or ([0, 0], [s.W, s.C])
        return dict(out, public_actions=[], later_readable_state={}, selected_debit=q, available=a)
def name(r): return tuple(r) if type(r) is list else r
def record(out):
    """the lines of a record in the form of Run.lines"""
    L = []; proj = None; ordinal = lambda e: e["commit_ordinal"]
    for r in map(json.loads, out.splitlines()):
        if r["kind"] == "public-projection": proj = r["projection"]; continue
        if r["kind"] == "private-event":
            pub = next((f for f in r["fragments"] if f["phase"] == "Stage"), {}); quote = r["fragments"][0]; c = r["terminal"].get("commit")
            formed = r["event"] in ("tuple", "case") or "interned" in pub or r["event"] in ("add", "sub", "compare") and pub.get("route") != "wrong-kind"
            ref = name(pub.get("reference")); hit = pub.get("interned")
            for k in ("primitive",):
                if ref is None and k in r: ref = name(r[k].get("reference"))
            L.append(["E", r["site"], r["visit"], r["activation"], r["requested"], r["event_debit"] if c else None, r["settled"], c and ordinal(c), ref if r["event"] != "call" and c else None,
                      hit, [ordinal(p["paid_event"]) for p in quote["prepayment"]] if "prepayment" in quote else None, r["event"]])
            continue
        t, key, a = r["transition"], r["site"], r["activation"]
        if t == "let-extension": L.append(["L", key, a, name(r["reference"]), r["bound_at_prefix"], ordinal(r["initializer_paid_event"]) if "initializer_paid_event" in r else None])
        elif t == "analysis-enter": L.append(["enter", key, a, r["visit"], r["subject_prefix_before"]])
        elif t == "analysis-subject-cut": L.append(["cut", key, a, r["visit"]])
        elif t == "analysis-select": x = r["selection"]; L.append(["select", key, a, r["visit"], x["kind"], x.get("position"), name(r["subject_reference"])])
        else:
            m = ["M", key, a, r["visit"], r["target"], r["selection"]]; sub = lambda l: [[b["binder"].split(".", 2)[2], name(b["reference"])] for b in l]
            if r["selection"] != "unreached":
                m += [r["callee_activation"], [[x["rule"], x["failing_position"], x["failure"]["payload_depth"], x["failure"]["reason"], sub(x["discarded_bindings"])] for x in r["rejected"]]]
                m += [r["selected"]["rule"], sub(r["selected"]["substitution"])] if r["selection"] == "matched" else [[name(x) for x in r["failure"]["argument_references"]]]
            L.append(m)
    return proj, L
def compare(d, out, code):
    s = Run(d); want = s.go()
    if want is None: return [] if code == 2 and not out else ["not refused"]
    if code: return ["exit %d" % code]
    proj, L = record(out); bad = [] if proj == want else ["projection %s %s" % (proj, want)]
    if len(L) != len(s.lines): bad.append("lines %d %d" % (len(L), len(s.lines)))
    for x, y in zip(L, s.lines):
        if x[0] == y[0] == "E":
            ev = x.pop(); y = list(y)
            if ev in ("add", "sub", "compare", "get", "length") and x[9] is None or ev in ("call", "entry", "local", "literal"): y[9] = None   # the record says nothing here
            if x[5] is None: y[8] = y[9] = None
        if x != y: bad.append("%s ≠ %s" % (x, y)); break
    tally.update(x[0] for x in s.lines); return bad
tally = Counter()
def own(repo):
    def docs(x, at):
        if isinstance(x, dict):
            if {"program", "pool", "grant", "context", "builtin_pool"} <= set(x): yield at, x
            else:
                for k, v in x.items(): yield from docs(v, at + "/" + (v.get("name") if isinstance(v, dict) and isinstance(v.get("name"), str) else str(k)))
        elif isinstance(x, list):
            for i, v in enumerate(x): yield from docs(v, at + "/" + (v.get("name") if isinstance(v, dict) and isinstance(v.get("name"), str) else str(i)))
    M = repo + "/compiler/m2/"
    files = sorted(glob.glob(M + "editions/E3/*/*.json")) + [M + "editions/E3/byte-cases.json"] + sorted(glob.glob(M + "development/*.json")) + sorted(glob.glob(repo + "/reference/ocaml/*-starts.json"))
    for f in files:
        for at, d in docs(json.load(open(f)), ""):
            if not at.endswith(HUGE): yield f[len(repo) + 1:] + at, d
HUGE = ("loop-5040/start", "own/deep/start", "own/deep-subjects/start")   # records above 20 MB: NOT RUN
def banks(b): return [json.loads(l) for p in ("/*0281*/DOCUMENTS-*.jsonl", "/*0282*/STARTS.jsonl") for f in sorted(glob.glob(b + p)) for l in open(f)]
def main():
    global PLANT
    ref, bank, repo = sys.argv[1:4]; PLANT = sys.argv[4] if len(sys.argv) > 4 else ""
    e3 = [(n, d) for n, d in own(repo) if d["context"]["descriptors"]["profile"] in ("a3a-pair", "a3b-pair")]
    for title, L in (("the 1,315", [(d["start"], d) for d in banks(bank)]), ("own files, edition 3", e3)):
        c = Counter(); bad = []; tally.clear()
        for n, d in L:
            b = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
            p = subprocess.run([ref, d["batch"] + "/" + d["start"], "linked-exact", "program-stdin", str(len(b))], input=b, capture_output=True, timeout=120)
            if d["context"]["schedule"] != "no-external-interruption": c["left out: schedule"] += 1; continue
            if b'"kind":"pre-entry"' in p.stdout[:9000] or p.returncode == 2 and b"live primitive" not in p.stderr: c["left out: refused or reported before entry"] += 1; continue
            x = compare(d, p.stdout, p.returncode); c["differ" if x else "agree"] += 1
            if x: bad.append((n, x[0]))
        print(title, len(L), dict(c), "lines compared", dict(tally))
        for x in bad[:6]: print("  ", *x)
if __name__ == "__main__":
    sys.setrecursionlimit(200000); threading.stack_size(512 << 20); t = threading.Thread(target=main); t.start(); t.join()
