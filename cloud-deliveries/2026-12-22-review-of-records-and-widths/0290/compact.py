"""PROPOSED short form that loses nothing and needs NO second run: members that are functions of the other members
and of the earlier lines are dropped, repeated subtrees are named by number, key lists are written once.
The decoder knows the rules below and nothing of the program, the start document or the prices.

usage: python3 -B compact.py CORPUS.pickle      encode, decode, compare every byte; sizes; how often each rule holds
       python3 -B compact.py --faults CORPUS.pickle     planted faults in rules, encoder and decoder must be seen

Text form: one JSON line for one record. A natural is itself; true, false, null are themselves; a new string is
itself; [0, x...] is a list; [k, x...] with k>0 is an object with the k-th key list; [[key...], x...] states the next
key list. Each string, list and object gets the next number when it is complete; -n names the n-th again.
A record of which a rule does not hold keeps the member; an absent member that a rule would add is listed in '~'.
Refused (None): a line that is not in the form S1. Such a stream must be kept whole."""
import gzip, json, lzma, pickle, sys, zlib
from collections import Counter, defaultdict
from toy_check import C, L
sys.set_int_max_str_digits(0)
add = lambda p, q: [p[0] + q[0], p[1] + q[1]]; minus = lambda p, q: [p[0] - q[0], p[1] - q[1]]
site = lambda r: r["definition"] + "." + r["occurrence"]
def paid(r): return dict(activation=r["activation"], commit_ordinal=r["committed_prefix_before"] + 1, definition=r["definition"], occurrence=r["occurrence"], site=r["site"], visit=r["visit"])
def part(r, phase, key): return next(f[key] for f in r["fragments"] if f["phase"] == phase)
def did(r, phase): return any(f["phase"] == phase for f in r["fragments"])
def out(f): return {k: v for k, v in f.items() if k != "phase"}
# A rule: (member, function of the record so far [and, for a fragment, the fragments before it] and of the stream so far)
COMMON = [(k, lambda r, s, k=k: s[k]) for k in ("batch", "observer", "start")] + [("start_context", lambda r, s: s["start_context"])]
EVENT = COMMON + [("site", lambda r, s: site(r)), ("initial", lambda r, s: s["initial"]), ("committed_prefix_before", lambda r, s: s["prefix"]), ("balances_before", lambda r, s: s["settled"]),
    ("activation", lambda r, s: s["activation"]), ("visit", lambda r, s: s["visits"][site(r)] + 1), ("request_prefix", lambda r, s: []), ("trail_prefix", lambda r, s: []), ("held_account", lambda r, s: []), ("outstanding", lambda r, s: [0, 0])]
FRAGMENT = [("requested", lambda f, r, b, s: r["requested"]), ("affordable", lambda f, r, b, s: r["requested"][0] <= r["balances_before"][0]), ("pair", lambda f, r, b, s: r["requested"]),
    ("construction_affordable", lambda f, r, b, s: r["requested"][1] <= r["balances_before"][1]), ("unreserved", lambda f, r, b, s: minus(r["balances_before"], f["pair"])),
    ("debit", lambda f, r, b, s: r["requested"]), ("paid_event", lambda f, r, b, s: paid(r)), ("publication", lambda f, r, b, s: out(next(x for x in b if x["phase"] == "Stage")))]
AFTER = [("event_debit", lambda r, s: part(r, "Commit", "debit") if did(r, "Commit") else [0, 0]), ("committed_prefix_after", lambda r, s: r["committed_prefix_before"] + did(r, "Commit")),
    ("settled", lambda r, s: minus(r["balances_before"], r["event_debit"])), ("committed_pair", lambda r, s: add(s["total"], r["event_debit"])), ("latest_debit", lambda r, s: r["event_debit"] if did(r, "Commit") else s["latest"]),
    ("attempted_debit", lambda r, s: r["requested"]), ("debit_attempted", lambda r, s: r["requested"] is not None), ("deficits", lambda r, s: [max(0, a - b) for a, b in zip(r["requested"], r["balances_before"])]),
    ("holds_reached", lambda r, s: [f["pair"] for f in r["fragments"] if f["phase"] in ("FullHold", "WorkHold")]), ("holds_consumed", lambda r, s: [r["event_debit"]] if did(r, "Commit") else []),
    ("holds_released", lambda r, s: [] if did(r, "Commit") else r["holds_reached"]), ("terminal", lambda r, s: {"commit": paid(r)})]
STRUCTURE = COMMON + [("site", lambda r, s: site(r)), ("available", lambda r, s: s["settled"]), ("committed_prefix", lambda r, s: s["prefix"]), ("activation", lambda r, s: s["activation"])]
LAST = COMMON[:3]; ACCESS = [("observer", lambda a, r, b, s: r["observer"]), ("phase", lambda a, r, b, s: "Projection")]
RULES = {"private-event": (EVENT, "fragments", FRAGMENT, AFTER), "private-structure": (STRUCTURE, None, (), ()), "public-projection": (LAST, "private_projection_accesses", ACCESS, ())}
tally = defaultdict(Counter)
def attempt(f, *a):
    try: return True, f(*a)
    except (KeyError, StopIteration, TypeError, IndexError): return False, None
def same(a, b): return C(a) == C(b)
def state(): return {"visits": Counter(), "prefix": 0, "total": [0, 0], "latest": [0, 0]}
def learn(s, r):
    """The stream so far, from whole records only; both sides call it with the same record."""
    for k in ("batch", "observer", "start", "start_context", "initial", "settled", "activation"):
        if r.get(k) is not None: s[k] = r[k]
    if "settled" in r: s["prefix"], s["total"], s["latest"] = r["committed_prefix_after"], r["committed_pair"], r["latest_debit"]; s["visits"][r["site"]] += 1
    c = next((f for f in r.get("fragments", ()) if f.get("phase") == "Stage"), {})
    if isinstance(c.get("activation"), int): s["activation"] = c["activation"]
def drop(kind, full, rules, *ctx):
    """full: whole object -> object without what the rules give back."""
    known = {k: v for k, v in full.items() if k not in {m for m, _ in rules}}; rest = dict(known); absent = []
    for m, f in rules:
        ok, v = attempt(f, known, *ctx)
        if m not in full: absent += [m] if ok else []; continue
        hit = ok and same(v, full[m]); tally[kind, m][hit] += 1
        if not hit: rest[m] = full[m]
        known[m] = full[m]
    if absent: rest["~"] = absent
    return rest, known
def fill(rest, rules, *ctx):
    known = {k: v for k, v in rest.items() if k != "~"}; gone = rest.get("~", [])
    late = {m for m, _ in rules if m in known}; kept = {m: known.pop(m) for m in late}
    for m, f in rules:
        if m in kept: known[m] = kept[m]; continue
        if m in gone: continue
        ok, v = attempt(f, known, *ctx)
        if ok: known[m] = v
    return known
def shrink(r, s):
    if r.get("kind") not in RULES or "~" in r: return {"!": r}
    first, inner, small, after = RULES[r["kind"]]; k = r["kind"]
    if inner and not (isinstance(r.get(inner), list) and all(isinstance(x, dict) and "~" not in x for x in r[inner])): return {"!": r}
    late = {m for m, _ in after} & set(r); body = {m: v for m, v in r.items() if m not in late and m != inner}
    rest, known = drop(k, body, first, s)
    if inner:
        rows = r[inner]; rest[inner] = [drop(k + "/" + inner, x, [q for q in small if q[0] in x], known, rows[:i], s) for i, x in enumerate(rows)]
        rest[inner] = [dict(a, **({"?": sorted(set(x) - set(a))} if set(x) - set(a) else {})) for (a, _), x in zip(rest[inner], rows)]; known[inner] = rows
    tail, _ = drop(k, {**known, **{m: r[m] for m in late}}, after, s)
    rest.update({m: v for m, v in tail.items() if m in late}); gone = rest.get("~", []) + tail.get("~", [])
    if gone: rest["~"] = gone
    return rest
def grow(x, s):
    if "!" in x: return x["!"]
    first, inner, small, after = RULES[x["kind"]]; gone = x.get("~", []); late = {m for m, _ in after} & set(x)
    known = fill({m: v for m, v in x.items() if m not in late and m != inner}, first, s)
    if inner:
        rows = []
        for a in x[inner]: need = a.get("?", []); rows.append(fill({m: v for m, v in a.items() if m != "?"}, [q for q in small if q[0] in a or q[0] in need], known, rows[:], s))
        known[inner] = rows
    return fill({**known, **{m: x[m] for m in late}, **({"~": gone} if gone else {})}, after, s)
def encode(raw):
    s = state(); seen = {}; shapes = {}; lines = []
    if raw and not raw.endswith(b"\n"): return None
    def put(v):
        if v is None or isinstance(v, (bool, int)): return v
        key = C(v)
        if key in seen: return -seen[key]
        if isinstance(v, str): o = v
        elif isinstance(v, list): o = [0, *map(put, v)]
        else:
            ks = tuple(sorted(v)); h = shapes.get(ks) or list(ks); shapes.setdefault(ks, len(shapes) + 1); o = [h, *[put(v[k]) for k in ks]]
        seen.setdefault(key, len(seen) + 1); return o
    for l in raw.split(b"\n")[:-1]:
        try: r = json.loads(l.decode("utf-8")); ok = isinstance(r, dict) and L(r) == l + b"\n"
        except ValueError: ok = False
        if not ok: return None
        lines.append(json.dumps(put(shrink(r, s)), ensure_ascii=False, separators=(",", ":")).encode()); learn(s, r)
    return b"".join(l + b"\n" for l in lines)
def decode(b, broken=None):
    s = state(); seen = [None]; shapes = [None]; res = []; have = set()
    def get(v):
        if v is None or isinstance(v, bool): return v
        if isinstance(v, int): return v if v >= 0 else seen[-v]
        if isinstance(v, str): x = v
        elif v[0] == 0 and not isinstance(v[0], list): x = [get(y) for y in v[1:]]
        else:
            if isinstance(v[0], list): shapes.append(v[0]); ks = v[0]
            else: ks = shapes[v[0]]
            x = dict(zip(ks, [get(y) for y in v[1:]]))
        seen.append(x); return x
    for l in b.split(b"\n")[:-1]:
        r = grow(get(json.loads(l.decode("utf-8"))), s); learn(s, r); res.append(L(r))
    return b"".join(res)
def main(corpus):
    import time
    runs = pickle.load(open(corpus, "rb")); groups = defaultdict(lambda: [0] * 9); bad = kept = 0; t0 = time.time(); joined = defaultdict(lambda: [[], []])
    for g, n, o, doc, code, raw, err in runs:
        e = encode(raw); G = groups[g]; G[0] += 1; G[1] += len(raw)
        if e is None: kept += 1; e = raw; G[8] += 1
        elif decode(e) != raw: bad += 1; print("LOST", g, n, o)
        z = [zlib.compress(raw, 9), lzma.compress(raw, preset=6), e, zlib.compress(e, 9), lzma.compress(e, preset=6)] if raw else [b""] * 5
        for i, x in enumerate(z): G[2 + i] += len(x)
        G[7] += len(doc or b""); joined[g][0].append(raw); joined[g][1].append(e)
    print(f"runs {len(runs)}, not in the form S1 and kept whole {kept}, bytes not restored in {bad}; {time.time() - t0:.0f} s")
    print(f"{'group':15}{'runs':>5}{'whole':>10}{'deflate':>9}{'xz':>9}{'compact':>9}{'+deflate':>9}{'+xz':>9}{'documents':>10}{'kept':>5} | group as one file: xz, compact+xz")
    T = [0] * 9
    for g, G in sorted(groups.items()):
        print(f"{g:15}{G[0]:5}{G[1]:10}{G[2]:9}{G[3]:9}{G[4]:9}{G[5]:9}{G[6]:9}{G[7]:10}{G[8]:5} |", *(len(lzma.compress(b"".join(x))) for x in joined[g])); T = [a + b for a, b in zip(T, G)]
    print(f"{'all':15}{T[0]:5}{T[1]:10}{T[2]:9}{T[3]:9}{T[4]:9}{T[5]:9}{T[6]:9}{T[7]:10}{T[8]:5}")
    print("\nmembers given back by a rule (held / not held and therefore kept), all groups:")
    for (k, m), c in tally.items(): print(f"  {k + '.' + m:58}{c[True]:7}{c[False]:7}")
    return bad
def faults(corpus):
    runs = [r for r in pickle.load(open(corpus, "rb")) if r[0] in ("E3-mixed", "E3-derived") and r[5] and len(r[5]) < 300000]; global learn, minus
    def lost(dec=decode): return sum(1 for r in runs if attempt2(dec, encode(r[5])) != r[5])
    def attempt2(f, x):
        try: return f(x)
        except Exception as e: return repr(e)
    print("runs", len(runs), "restored", len(runs) - lost()); good = [encode(r[5]) for r in runs]
    cases = {}
    hold, learn = learn, lambda s, r, old=learn: (old(s, r), s["visits"].clear()); cases["the decoder forgets the visit counters"] = sum(attempt2(decode, e) != r[5] for e, r in zip(good, runs)); learn = hold
    hold, minus = minus, lambda p, q: [p[0] - q[0], p[1]]; cases["the decoder leaves the construction balance"] = sum(attempt2(decode, e) != r[5] for e, r in zip(good, runs)); minus = hold
    cases["one natural of the short form changed"] = sum(attempt2(decode, e.replace(b",1,", b",2,", 1)) != r[5] for e, r in zip(good, runs))
    cases["the last line of the short form missing"] = sum(attempt2(decode, b"".join(e.splitlines(True)[:-1])) != r[5] for e, r in zip(good, runs))
    cases["two lines exchanged"] = sum(attempt2(decode, b"".join((lambda x: [x[1], x[0], *x[2:]] if len(x) > 1 else x)(e.splitlines(True)))) != r[5] for e, r in zip(good, runs))
    for k, v in cases.items(): print(f"  {k:46} not restored in {v} of {len(runs)}"); assert v
    odd = 0
    for r in runs[:20]:                      # a record that breaks every rule must still come back
        x = [json.loads(l) for l in r[5].splitlines()]
        for y in x: y.update({k: v for k, v in (("settled", [7, 7]), ("site", "wrong"), ("visit", 99), ("available", [0, 0])) if k in y}); y.pop("terminal", None); y.pop("batch", None)
        b = b"".join(map(L, x)); odd += decode(encode(b)) != b
    print("  records changed against the rules, not restored:", odd, "of 20"); assert not odd
if __name__ == "__main__": sys.exit(bool(faults(sys.argv[2]) if sys.argv[1] == "--faults" else main(sys.argv[1])))
