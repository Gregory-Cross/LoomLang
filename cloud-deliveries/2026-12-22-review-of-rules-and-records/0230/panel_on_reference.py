"""The author's panel programs, translated into E3 start documents, on the reference evaluator, against the author's own recursive model.
This asks what the author's two models can't: do both share a wrong reading of the pages? usage: panel_on_reference.py DOT_0230_DIR [EVALUATOR] [STRIDE]
Compared: ending, result kind, balances, commits, and the order of all lines (event, site, visit, activation, price; enter/select/head/cut)."""
import collections, sys
import kit
from kit import go
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
if len(sys.argv) > 2: kit.EXE = sys.argv[2]
STRIDE = int(sys.argv[3]) if len(sys.argv) > 3 else 1
import panel, supplement
from model_recursive import run as model
def value(v): return v if isinstance(v, int) else ("t", *map(value, v[1])) if v[0] == "tuple" else (v[1], v[2], value(v[3]))
def term(e):
    t, *s = e
    if t == "lit": return ["k", value(s[0])]
    if t == "local": return ["l", s[0]]
    if t == "let": return ["let", s[0], term(s[1]), term(s[2])]
    if t == "analysis": return ["of", term(s[0]), s[1], [[j, k, term(b)] for j, k, b in s[2]], term(s[3])]
    if t == "tuple": return ["t", *map(term, s[0])]
    if t == "case": return ["c", s[0], s[1], term(s[2])]
    assert not s[2]; return ["call", s[0], *map(term, s[1])]
def pattern(p):
    tags, var = p
    out = var
    for c, j in reversed(tags): out = (c, j) if out is None else (c, j, out)
    return out
def sites(e, out):
    """The author's written path of each site, in the order in which kit.build numbers them: a site before its children, children in written order."""
    site, t, *s = e; out.append(site)
    for x in (s[1:] if t == "let" else [s[0], *(b for _, _, b in s[2]), s[3]] if t == "analysis" else s[0] if t == "tuple" else [s[2]] if t == "case" else s[1] if t == "call" else []): sites(x, out)
    return out
def shown(v): return str(v) if isinstance(v, int) else "⟨" + ",".join(map(shown, v[1])) + "⟩" if v[0] == "tuple" else "%s.%d(%s)" % (v[1], v[2], shown(v[3]))
CHOICES = (("a", 3), ("b", 2)); tally = collections.Counter(); bad = 0
def one(key, defs, inp, grant):
    global bad
    cfg = panel.annotate(defs); names = {}
    for f, (_, root, heads) in cfg.items():
        found = sites(root, []) if root else [x for _, b in heads for x in sites(b, [])]
        for i, s in enumerate(found): names[f + ".n%d" % i] = s
    mine = {f: ("root", list(p), term(r)) if r else ("rules", list(p), [([pattern(q) for q in h], term(b)) for h, b in hs]) for f, (p, r, hs) in defs.items()}
    r = go(kit.build("P", mine, value(inp), *grant, choices=CHOICES, entry="root", select=("root", "entry", 1)), exe=kit.EXE)
    assert r["code"] == 0, (key, r["err"])
    end, left, commits, trace, sample = model(cfg, inp, grant, ("root.entry", 1))
    want = [end[0] if end[0] != "cut" else {"W": "work", "C": "construction"}[end[1]], shown(end[1]) if end[0] == "return" else [shown(x) for x in end[4]] if end[0] == "failure" else None, list(left), commits]
    for x in trace:
        if x[0] == "quote": pending = x
        elif x[0] == "commit": want.append(("commit", x[1], x[2], x[3], x[5], x[4]))
        elif x[0] == "cut": want.append(("refused", x[1], x[2], x[3], pending[4]))
        elif x[0] == "enter": want.append(("enter", x[1], x[2], x[3]))
        elif x[0] == "select": want.append(("select", x[1], x[2], x[3], x[4]))
        elif x[0] == "subject-cut": want.append(("subject-cut", x[1], x[2], x[3]))
        elif x[0] == "unreached": want.append(("unreached", x[1], x[2], x[3]))
        elif x[0] == "head": want.append(("head", x[2], x[3], x[5], sum(len(p[1]) for p in x[4])))  # callee activation, rule, hit, reads
    p = r["end"]["projection"]; got = []; W, C = grant; n = 0
    for x in r["rows"][:-1]:
        s = names.get(x["site"], x["site"]); a = x.get("activation") or 0
        if x["kind"] == "private-event":
            q = tuple(x["requested"])
            if x["phase"] == "Commit": n += 1; W -= q[0]; C -= q[1]; got.append(("commit", s, x["visit"], a, q, n))
            else: got.append(("refused", s, x["visit"], a, q))
        elif x["transition"] == "analysis-enter": got.append(("enter", s, x["visit"], a))
        elif x["transition"] == "analysis-select": q = x["selection"]; got.append(("select", s, x["visit"], a, {"branch": q.get("position"), "else": "else", "Q-CaseNone": "outside"}[q["kind"]]))
        elif x["transition"] == "analysis-subject-cut": got.append(("subject-cut", s, x["visit"], a))
        elif x["transition"] == "rule-selection":
            if x["selection"] == "unreached": got.append(("unreached", s, x["visit"], a)); continue
            for h in (*x["rejected"], *([x["selected"]] if "selected" in x else [])): got.append(("head", x["callee_activation"], h["rule"], "miss" if "failing_position" in h else "hit", len(h["accesses"])))
    if "failure" in p: head = ["failure", [str(v) for v in p["failure"]["payload"]["arguments"]]]
    elif "stop" in p: head = [p["stop"]["axis"], None]
    else: head = ["return", str(p["result"])]
    got = [*head, [W, C], n, *got]
    # The model counts no read for a variable, and one for the empty test, as the reference does.
    tally["runs"] += 1; tally[head[0]] += 1; tally["lines"] += len(got) - 4
    if grant == (128, 64): tally["checks of the rectangle"] += (129 - W) * (65 - C) + 1
    if got != want:
        bad += 1
        if bad < 4: print("DIFFERS", key, grant); print([(g, w) for g, w in zip(got, want) if g != w][:3], len(got), len(want))
if __name__ == "__main__":
    groups = [("nested, no guard", (x for x in panel.configs() if x[0][3] < 7)), ("nested, guards removed", supplement.mirrored()),
              ("tail", panel.tails()), ("special without guards", ((k, d, v) for k, d, v in supplement.special() if k[1] not in (4, 6, 8)))]
    for name, programs in groups:
        tally.clear(); before = bad
        for index, (key, defs, inp) in enumerate(programs):
            if name.startswith("nested") and index % STRIDE: continue
            tally["programs"] += 1
            one(key, defs, inp, (128, 64))
            full = model(panel.annotate(defs), inp, (128, 64), ("root.entry", 1)); w, c = 128 - full[1][0], 64 - full[1][1]
            one(key, defs, inp, (w - 1, c))
            if c: one(key, defs, inp, (w, c - 1))
        print(name, dict(tally), "differ:", bad - before, flush=True)
    sys.exit(bad > 0)
