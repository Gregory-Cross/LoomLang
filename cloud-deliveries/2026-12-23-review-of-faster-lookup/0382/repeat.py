"""usage: repeat.py REF BRANCH_ROOT X   (X is any word)   Takes the old and new programs out of the author's captured inputs (as data), reruns them, then runs both on own arguments.
Law checked on evaluator records only: same outcome, same C, W_old - W_new = selections of a transformed definition by a head other than its catch-all (library);
W_new - W_old = 2 + catch-alls taken (checkers, unary)."""
import base64, collections, glob, gzip, hashlib, io, json, os, random, re, sys, tarfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../shared")
import ref, model
REF, BR, O = sys.argv[1:4]; D = glob.glob(BR + "/dot-deliveries/*DOT-0382-*")[0]
x = next(x for x in json.load(open(D + "/ARCHIVE-INDEX.json")) if x["name"] == "captures.tar")
raw = gzip.decompress(b"".join(base64.b64decode(open(D + "/" + p, "rb").read()) for p in x["parts"])); assert hashlib.sha256(raw).hexdigest() == x["raw_sha256"]
g = collections.defaultdict(list)
with tarfile.open(fileobj=io.BytesIO(raw)) as t:
    for m in t:
        k = re.match(r"captures/(.*)-(input|out)-(\d+)\.gz\.b64$", m.name)
        if k: g[k[1], k[2]].append((k[3], base64.b64decode(t.extractfile(m).read())))
F = {k: gzip.decompress(b"".join(b for _, b in sorted(v))) for k, v in g.items()}
def look(d, o="linked-exact"):
    e, out, err = ref.run(REF, d, o); assert e == 0, (d["start"], e, err[:300])
    rs = ref.records(out); ev = [r for r in rs if r["kind"] == "private-event"]; p = rs[-1]["projection"]
    sel = [r for r in rs if r.get("transition") == "rule-selection" and r["selection"] == "matched"]
    heads = sum(str(r["selected"]["body"]).find("fallbackRoot") < 0 and any(q["body"] == "fallbackRoot" for q in d["program"]["definitions"][r["target"]]["rules"]) for r in sel)
    return dict(out={k: p[k] for k in ("result", "stop", "failure") if k in p}, paid=ev[-1]["committed_pair"], steps=ev[-1]["committed_prefix_after"], heads=heads, back=sum(str(r["selected"]["body"]).find("fallbackRoot") >= 0 for r in sel), rs=rs)
keys = sorted({k for k, _ in F}); same = 0
for k in keys:
    b = F[k, "input"]; e, out, err = ref.run(REF, b, "ordinary"); same += out == F[k, "out"]
print("author's captured starts rerun here:", len(keys), "byte-equal outputs:", same)
rng = random.Random(382); model_bad = []
def store(d, v):
    P = d["pool"]; C = dict(d["declarations"], option=2, order=3, truth=2)
    if isinstance(v, int): c = v
    elif v[0] == "t": c = ["tuple", [store(d, q) for q in v[1:]]]
    else: c = ["case", v[1], C[v[1]], v[2], store(d, v[3])]
    for k, q in P.items():
        if q == c: return k
    P["own%d" % len(P)] = c; return "own%d" % (len(P) - 1)
def pair(key, v, tag, grant=None):
    r = []
    for mode in ("old", "new"):
        d = json.loads(F[key + "-" + mode, "input"]); d["admissions"][d["offered"][0]] = store(d, v); d["start"] = "%s-%s-%s" % (key, tag, mode)
        d["selection"] = [d["program"]["entry"], "entry", 1]
        if grant: d["grant"] = dict(grant)
        a = look(d); r.append(a)
        if json.loads(json.dumps(model.predict(d))) != json.loads(json.dumps(model.reduce(a["rs"]))): model_bad.append(d["start"])
        b = look(d, "ordinary"); assert (a["out"], a["paid"]) == (b["out"], b["paid"])
    return r
z = lambda n: ("c", "zrow", 0, n) if n >= 0 else ("c", "zrow", 1, -n - 1)
nat = lambda: rng.choice([0, 1, 2, 3, 5, 8, 13, 100, 255, 256, 10**9])
def odd(): return rng.choice([nat(), ("t",), ("t", 1, z(2)), ("c", "option", 0, ("t",)), ("c", "option", 1, z(-3)), ("c", "order", 2, ("t",)), ("c", "zrow", rng.randrange(2), ("t",)), ("c", "zrow", rng.randrange(2), z(4)), ("c", "qcmd", rng.randrange(15), nat())])
sg = lambda: z(rng.choice([-1, 1]) * nat())
names = "magpack z_add z_cmp z_main z_mul z_neg z_size z_sub".split()
print("\nlibrary: definition | author's start old->new paid | own starts, matched/ran the catch-all/no saving, deltas seen, faults")
for i, n in enumerate(names, 1):
    key = "L%02d-valid" % i; a, b = look(json.loads(F[key + "-old", "input"])), look(json.loads(F[key + "-new", "input"]))
    N, deltas, bad, back = 0, collections.Counter(), 0, 0
    for j in range(40):
        if n == "z_main": args = [("c", "qcmd", rng.randrange(15), rng.choice([sg(), ("t", sg(), sg()), ("t", ("c", "option", 1, ("t", sg(), nat())), ("c", "option", 1, ("t", sg(), nat()))), odd()]))]
        elif n == "magpack": args = [sg(), nat()]
        else: args = [sg()] + ([sg()] if n in ("z_add", "z_cmp", "z_mul", "z_sub") else [])
        if j % 4 == 0: args[0] = odd()
        if j % 7 == 0: args[-1] = odd()
        u, w = pair(key, ("t", *args), str(j)); N += 1; dl = u["paid"][0] - w["paid"][0]; deltas[dl] += 1; back += w["back"] > 0
        bad += not (u["out"] == w["out"] and u["paid"][1] == w["paid"][1] and dl == w["heads"] and u["steps"] - w["steps"] == dl)
    print("frac_" + n, "|", a["paid"], "->", b["paid"], "| starts", N, "with catch-all", back, "deltas", dict(sorted(deltas.items())), "faults", bad)
print("\ncheckers: family | author's start old->new | own starts, deltas, outcomes, faults")
def val(d, k):
    v = d["pool"][k]
    if isinstance(v, int): return v
    return ("t", *(val(d, q) for q in v[1])) if v[0] == "tuple" else ("c", v[1], v[3], val(d, v[4]))
def mutate(v):
    if isinstance(v, int): return rng.choice([v, v, v, v, v + 1, max(0, v - 1), 2 * v, 0, 1])
    if v[0] == "t": return ("t", *(mutate(q) for q in v[1:])) if len(v) < 2 or rng.random() < .95 else v[:-1]
    return ("c", v[1], v[2], mutate(v[3]))
leaf = ("c", "pcert", 0, ("t",)); cl = lambda j, q: ("c", "claim", j, q)
own = dict(prime=[("t", 91, cl(1, ("t", 7, 13))), ("t", 91, cl(1, ("t", 7, 12))), ("t", 1, cl(0, leaf)), ("t", 0, cl(2, ("t",))), ("t", 3, cl(0, ("c", "pcert", 1, ("t", 2, ("t", ("t", 2, 1, 1, leaf)))))), 5, ("t", 97, cl(2, ("t",)))], pell=[7, ("t", 3, 2, 1, 0, 1, ("t", ("t", 1, 1, 1), ("t", 1, 2, 1))), ("t",)], shortest=[7, ("t",)])
for f in ("prime", "pell", "shortest"):
    key = "G-" + f; o = json.loads(F[key + "-old", "input"]); a, b = look(o), look(json.loads(F[key + "-new", "input"])); base = val(o, o["admissions"][o["offered"][0]])
    deltas, outs, bad, seen = collections.Counter(), collections.Counter(), 0, set()
    for j, v in enumerate(own[f] + [mutate(base) for _ in range(60)]):
        if v in seen: continue
        seen.add(v); u, w = pair(key, v, str(j)); dl = w["paid"][0] - u["paid"][0]; deltas[dl] += 1; outs[str(u["out"])[:60]] += 1
        bad += not (u["out"] == w["out"] and u["paid"][1] == w["paid"][1] and dl == 2 + w["back"])
    print(f, "|", a["paid"], "->", b["paid"], "| starts", len(seen), "deltas", dict(deltas), "faults", bad, "outcomes", dict(outs))
u, w = pair("L07-valid", ("t", z(5)), "tight", dict(W=8, C=0)); print("\ntight grant 8,0: z_size(zrow.0(5)) old", u["out"], u["paid"], "new", w["out"], w["paid"])
for t in (6, 7, 8): u, w = pair("L07-valid", ("t", z(5)), "t%d" % t, dict(W=t, C=0)); print("  W", t, "old", u["out"], "new", w["out"])
print("own model against evaluator on all own starts: differences", len(model_bad), model_bad[:5])
