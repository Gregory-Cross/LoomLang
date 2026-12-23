"""One change at a time in a few starts: does the compiler's route give the evaluator's answer? A search for disagreements, no proof.
python3 -B spread.py REPO REF EMPTY_FOLDER SECONDS      Fixed seed. All changes at each place of the JSON tree, then random byte changes, until the time is up."""
import copy, json, random, sys, time
from collections import Counter
from common import *
from image import Image
import own
repo, ref, work, seconds = sys.argv[1:5]
I, end, rng = Image(repo, work), time.monotonic() + float(seconds), random.Random(285)
P, T = own.P, ["tuple", []]
def base(profile, f=None):
    d = own.doc(profile, [["a", 2], ["b", 1]], dict(n=1, z=0, e=T, c=["case", "a", 2, 1, "n"], t=["tuple", ["c", "n"]], w=["natural", 2, "01"]), dict(W=99, C=30),
        d=own.fn("r", r=["let", "i", "m"], i=["prim", "add", ["u", "u"]], u=P, m=["tuple", ["k", "g", "q"]], k=["case", "b", 0, "v"], v=["local", "d.r"], g=["get", "l", "j"], l=["literal", "t"], j=["local", "d.p"], q=["call", "f", ["y"]], y=["length", "s"], s=P),
        f=f or dict(parameters=["q"], sites=dict(t=["local", "f.q"]), root="t"))
    d["builtin_pool"] = ["e"]; d["admissions"]["g"] = "t"; d["selection"] = ["d", "u", 1]; return d
an = dict(parameters=["q"], root="x", sites=dict(x=["case_of", "s", "a", [[0, "y"], [1, "w"]], "z"], s=["local", "f.q"], y=["local", "f.x.b0"], w=T, z=["local", "f.q"]))
ru = dict(parameters=["q", "o"], sites=dict(x=["local", "f.r0.v"], y=T), rules=[dict(patterns=[["con", "a", 1, [["var", "v"]]], ["var", "w"]], body="x"), dict(patterns=[["con", "b", 0, []], ["var", "w"]], body="y")])
stop = base("a3a-pair"); stop["context"]["schedule"] = dict(selection=["d", "v", 1], after="hold", cause="c")
rb = base("a3a-pair", ru); rb["program"]["definitions"]["d"]["sites"].update(q=["call", "f", ["y", "o"]], o=P)
BASES = [base("a3a-pair"), stop, base("a3b-pair", an), base("a3a-pair", an), rb]
def places(x, at=()):
    yield at
    if isinstance(x, (dict, list)):
        for k in (x if isinstance(x, dict) else range(len(x))): yield from places(x[k], at + (k,))
def get(d, at):
    for k in at: d = d[k]
    return d
def put(d, at, v):
    if not at: return v
    d = copy.deepcopy(d); get(d, at[:-1])[at[-1]] = v; return d
def tree():
    for b in BASES:
        for at in places(b):
            x = get(b, at)
            for v in (0, 1, 2, "", "x", "a.b", "entry", "option", None, [], {}, [x], 1 << 70): 
                if v != x or type(v) is not type(x): yield put(b, at, v)
            if at:
                p = get(b, at[:-1]); c = copy.deepcopy(b); q = get(c, at[:-1])
                if isinstance(p, dict):
                    del q[at[-1]]; yield c
                    for new in ("zz", "", "entry", "x.y"): yield put(b, at[:-1], {(new if k == at[-1] else k): v for k, v in p.items()})
                    for k in p:
                        if p[k] != x: yield put(b, at, p[k])
                else:
                    del q[at[-1]]; yield c
                    c = copy.deepcopy(b); get(c, at[:-1]).insert(at[-1], copy.deepcopy(x)); yield c
                    for v in p:
                        if v != x: yield put(b, at, v)
def bytes_():
    texts = [own.raw(b).encode() for b in BASES]
    while True:
        t = bytearray(rng.choice(texts)); i = rng.randrange(len(t)); k = rng.randrange(3); c = rng.choice(b'0129"\\{}[],:. \t\nna-+eE\x00\x7f\x80\xc3\xa9\xff')
        if k == 0: del t[i]
        elif k == 1: t[i] = c
        else: t.insert(i, c)
        yield bytes(t)
kinds, apart, seen, done, causes = Counter(), {}, set(), Counter(), Counter()
def one(raw, how):
    observer = BOTH[len(seen) % 2]
    if raw in seen: return
    seen.add(raw); done[how] += 1
    want = answer(*evaluator(ref, raw, observer)); out = evaluator(ref, raw, observer)[1]
    stage, code, iout, text = I.refuse(raw, observer)
    m = COUNT.search(text)
    got = "later" if text.endswith("not supported yet") else "document" if stage != "image" or code == 2 and not m else "count %s" % m.group(1) if m else ("same bytes" if out == iout else "other bytes") if code == 0 else "exit %s" % code
    mine = "count %d" % want[1] if want[0] == "count" else "document" if want[0] in ("document", "screen") else "same bytes"
    kinds[want[0], got.split()[0] if m else got] += 1
    if want[0] in ("report", "run"):
        c = json.loads(raw)["context"]["descriptors"]
        if want[0] == "report": causes[c["profile"], want[1]["report"]["cause"]] += 1
        if got == "document" and (c["canonical"], c["hash"]) != ("K0", "H0"): text = "canonical or hash is not K0, H0"
    if got != mine: apart.setdefault((want[0], got, re.sub(r"[0-9]+|'[^']*'", "#", text)[:70]), []).append((observer, raw, str(want[1])[:150], stage + ": " + text[:150]))
whole = True
for d in tree():
    if time.monotonic() > end: whole = False; break
    one(own.raw(d).encode(), "tree")
    for f in ([] if I.programs % 500 else I.folder.glob("*.exe")): f.unlink()
start = time.monotonic()
g = bytes_()
while time.monotonic() < end and done["bytes"] < 3000: one(next(g), "bytes")
print("changed starts:", dict(done), "| every change of the tree tried:", whole, "| CAPPED by time:", time.monotonic() >= end)
for k, n in sorted(kinds.items()): print("  evaluator", k[0], "| compiler", k[1], n)
print("one-ground reports:"); [print("  ", *k, n) for k, n in sorted(causes.items())]
print("sorts of disagreement:", len(apart))
for k, v in sorted(apart.items(), key=lambda x: -len(x[1])):
    s = min(v, key=lambda x: len(x[1])); print("  %d x" % len(v), *k, "\n     ", s[0], s[2], "||", s[3], "\n     ", s[1][:200].decode("utf-8", "replace"))
