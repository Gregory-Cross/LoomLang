"""cmp.py SEED COUNT KIND OLD NEW [stderr] : KIND a3b-pair, a3a-pair, a2-pair, a4-pair, older, obtained.  Old against new, exit, every byte of the record, and the words by kind.
Per drawn start: huge grant under both observers; then from its own payments: exactly the whole price, one work less, one construction less, five random prefixes exact, and stops at random places; a third gets a fault."""
import collections, concurrent.futures as cf, glob, hashlib, json, os, random, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import gen
sys.set_int_max_str_digits(0)
seed, count, kind, old, new = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]; ERR = sys.argv[6:] == ["stderr"]
S = Path(__file__).resolve().parents[1]; OBS = ("ordinary", "linked-exact"); tally, diffs, words = collections.Counter(), [], collections.Counter()
def ask(img, args, raw, env=None):
    try: p = subprocess.run([img, *args], input=raw, capture_output=True, timeout=6); return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired: return "slow", b"", b""
def judge(key, obs, raw, mode="program-stdin", args=None):
    a = args or [key, obs, mode, str(len(raw))]; o, n = ask(old, a, raw), ask(new, a, raw); tally["runs"] += 1
    end = "slow" if "slow" in (o[0], n[0]) else "exit %s" % o[0]
    if o[0] == 0 and o[1]:
        l = o[1].rstrip(b"\n").rsplit(b"\n", 1)[-1]
        end = "pre-entry" if b'"kind":"pre-entry"' in l else "result" if b'"result":' in l else "stop work" if b'"axis":"work"' in l else "stop construction" if b'"axis":"construction"' in l else "failure" if b'"failure":' in l else "other end"
    tally[end] += 1
    if end != "slow" and (o[:2] != n[:2]): diffs.append((a[:3] if mode != "x" else a, end, o[0], n[0], raw.decode("utf-8", "replace")[:100000], str(o[2][-300:]), str(n[2][-300:])))
    elif end != "slow" and o[2] != n[2]:
        x, y = o[2], n[2]
        w = "+ profile unknown" if re.sub(rb'; the profile "[^\n]*" is unknown, check its spelling', b"", y) == x else "reserved faults" if b"the reserved roots have more than" in y else "OTHER"
        words[w] += 1
        if w == "OTHER": diffs.append((a[:3], "words", raw.decode("utf-8", "replace")[:3000], str(x[-300:]), str(y[-300:])))
    return o
dump = lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode("utf-8", "surrogatepass")
def keyof(d):
    try: return (d["fixture_key"] if "fixture_key" in d else d["batch"] + "/" + d["start"]) + ("/" + d["reading"] if "reading" in d else "")
    except Exception: return "k/k"
def one(j):
    R = random.Random("%d/%s/%d" % (seed, kind, j)); tally["starts"] += 1
    if kind == "obtained":
        run = "".join(R.choice(['"', "\\", "a", "/", "\x1f", "\x01", "\n", "\t", "\u00e9", "\x7f", "z" * 40]) for _ in range(R.randrange(1, 9))); num = lambda: str(R.choice([R.randrange(20), max(0, R.choice(gen.EDGE) + R.randrange(-1, 2)), R.getrandbits(100)]))
        op = R.choice(["Add", "Sub"]); ds = hashlib.sha256((S / "tr/t0/reference/ocaml" / (op.lower() + "-descriptor.json")).read_bytes()).hexdigest()
        ev = [["%s.site%s" % (op.lower(), q or ""), op, num(), num(), R.choice(["none"] * 9 + ["interrupt"])] for q in range(R.randrange(1, 4))]; g = [str(R.choice([R.randrange(60), 10**6])), str(R.choice([R.randrange(40), 10**6]))]
        for o in ("ordinary", "trial-exact"): judge(None, o, b"", "x", [run, o, ds, "1" * 64, "1" * 64, "obtained", "0", *g, "normal", R.choice(ev)[0], *sum(ev, [])])
        return
    if kind == "older":
        d = json.loads(R.choice(bank))
        if R.random() < .7: d["grant"] = dict(W=R.choice([R.randrange(30), R.randrange(200), 2500]), C=R.choice([R.randrange(8), R.randrange(60), 2500]))
        k = keyof(d); [judge(k, o, dump(d)) for o in OBS]; paid(R, d, k, 3)
        if R.random() < .4: t = gen.faulty(R, d); judge(keyof(json.loads(t)) if valid(t) else k, R.choice(OBS), t.encode("utf-8", "surrogatepass"))
        return
    d = gen.draw(R, "a3b-pair" if kind in ("a3a-pair", "a2-pair") else kind); d["context"]["descriptors"]["profile"] = kind
    k = keyof(d); [judge(k, o, dump(d)) for o in OBS]
    if j % 3 == 2:
        for _ in range(3): t = gen.faulty(R, d); judge(keyof(json.loads(t)) if valid(t) else k, R.choice(OBS), t.encode("utf-8", "surrogatepass"))
    else: paid(R, d, k, 5)
def valid(t):
    try: x = json.loads(t); return isinstance(x, dict) and isinstance(keyof(x), str) and "\0" not in keyof(x)
    except Exception: return False
def paid(R, d, k, many):
    raw = dump(d); o = ask(new, [k, "linked-exact", "program-stdin", str(len(raw))], raw)
    if o[0] != 0: return
    rows = [json.loads(l) for l in o[1].splitlines()]; ev = [r for r in rows if isinstance(r.get("committed_pair"), list) and r.get("site")]
    if not ev: return
    tally["events"] += len(ev); w, c = ev[-1]["committed_pair"]; grants = [(w, c), (max(0, w - 1), c), (w, max(0, c - 1))]
    for r in R.sample(ev, min(many, len(ev))): a, b = r["committed_pair"]; grants += [(a, b), (a + R.randrange(3), b), (w, b)][: 1 + (many > 3)]
    for q, (a, b) in enumerate(grants):
        x = copy_grant(d, a, b); judge(k, OBS[q % 2] if q > 1 else "linked-exact", dump(x)); tally["exact budgets"] += 1
    if isinstance(d["context"]["schedule"], str):
        for r in R.sample(ev, min(3, len(ev))):
            x = json.loads(dump(d)); x["context"]["schedule"] = dict(selection=[r["definition"], r["occurrence"], r.get("visit", 1)], after=R.choice(["before-quote", "hold", "commit"]), cause=R.choice(["timer", "\u00e9~/", "x\u007f"]))
            if R.random() < .5: x["grant"] = dict(W=w, C=c)
            judge(k, R.choice(OBS), dump(x)); tally["stops from outside"] += 1
def copy_grant(d, a, b): x = dict(d); x["grant"] = dict(W=a, C=b); return x
bank = []
if kind == "older":
    for f in sorted(glob.glob(str(S / "tr/t0/reference/ocaml/*program-starts.json")) + [str(S / "tr/t0/reference/ocaml/b13-author-starts.json")]): bank += [json.dumps(x) for x in json.load(open(f))]
    bank += [x for x in bank if '"reading": "A"' in x] * 6
with cf.ThreadPoolExecutor(2) as pool: list(pool.map(one, range(count)))
print(json.dumps(dict(kind=kind, seed=seed, tally=dict(tally), other_words=dict(words), differ=len(diffs)), sort_keys=True))
if diffs: Path(S / "log" / ("diff-%s-%d.json" % (kind, seed))).write_text(json.dumps(diffs, indent=1))
