"""Compare pages.py with the evaluator on changed starts. usage: python3 -B fuzz.py SEED RUNS  (both parts get RUNS starts; the bound is RUNS)."""
import collections, copy, glob, json, random, re, sys
from common import *
import pages, ways, translate_quiet as tq
rnd = random.Random(int(sys.argv[1])); N = int(sys.argv[2])
pool = [doc for _, _, _, _, want, doc, kw in ways.W if doc is not None and len(enc(doc)) < 4000]
pool += [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(REPO + "/compiler/m2/editions/E3/*/*.json"))]
pool = [p for p in pool if isinstance(p, dict) and "batch" in p and "start" in p and len(enc(p)) < 6000] + tq.starts
J = json.load(open(REPO + "/compiler/m2/editions/E3/byte-cases.json")); pool += [c["offer"] for c in J["reports"] + J["interruptions"]] * 3
def places(x, path=()):
    yield path
    for k, v in (x.items() if isinstance(x, dict) else enumerate(x) if isinstance(x, list) else ()): yield from places(v, path + (k,))
def get(x, p):
    for k in p: x = x[k]
    return x
def words(x, out):
    if isinstance(x, dict): [out.append(k) or words(v, out) for k, v in x.items()]
    elif isinstance(x, list): [words(v, out) for v in x]
    elif isinstance(x, str): out.append(x)
    return out
def change(d):
    d = copy.deepcopy(d); ps = [p for p in places(d) if p]; p = rnd.choice(ps); o = get(d, p[:-1]); k = p[-1]; v = o[k]; r = rnd.random()
    if r < .15 and isinstance(o, list): o.pop(k)
    elif r < .3 and isinstance(o, list): o.insert(k, copy.deepcopy(rnd.choice(o)))
    elif r < .2: del o[k]
    elif r < .35 and isinstance(o, dict): w = rnd.choice(words(d, [""])); (w in o) or o.__setitem__(w, o.pop(k))
    elif isinstance(v, bool) or isinstance(v, int): o[k] = rnd.choice([0, 1, 2, 3, v + 1, max(0, v - 1), "0"])
    elif isinstance(v, str) and r < .9: o[k] = rnd.choice(words(d, ["", "a.b", "entry", "option", "order", "truth", "a3a-pair", "a3b-pair", "zz"]))
    elif r < .95: o[k] = copy.deepcopy(get(d, rnd.choice(ps)))
    else: o[k] = rnd.choice([None, 0, "", [], {}])
    return d
if __name__ == "__main__":
    tally, msgs, causes, bad = collections.Counter(), collections.Counter(), collections.Counter(), []
    skipped = 0
    for i in range(N):
        d = rnd.choice(pool)
        for _ in range(rnd.choice([0, 1, 1, 1, 2, 2, 3])): d = change(d)
        if not isinstance(d, dict) or not isinstance(d.get("batch"), str) or not isinstance(d.get("start"), str): skipped += 1; continue
        obs = rnd.choice(["ordinary", "linked-exact"]); want, detail = pages.decide(d, obs) if pages.read(enc(d))[0] == "ok" else ("document", "reader")
        if detail == "other profile": skipped += 1; continue  # another edition answers it
        code, rows, err = run(d, obs); k = kind(code, rows, err); tally[k] += 1; ok = k == want
        if ok and k == "pre-entry": rep = rows[0]["report"]; ok = rep == detail; causes[rep["cause"]] += 1
        if ok and k == "several": ok = f"has {detail} pre-entry" in err
        if ok and k == "B14": ok = err.endswith("/" + detail.split(".")[1])
        if k == "document": msgs[re.sub(r'"[^"]*"|\S*/\S*|\b\d+\b', "_", err.split(" at /")[0])[:70]] += 1
        if not ok: bad.append((obs, want, detail, k, code, err[:200], enc(d).decode()[:1500]))
    print("documents", N, "skipped", skipped, dict(tally), "distinct causes", len(causes), "disagreements", len(bad))
    print("causes", dict(causes)); print("messages", len(msgs)); [print("  ", n, m) for m, n in msgs.most_common()]
    for b in bad[:12]: print("DISAGREE", b)
    # part two: bytes
    t2, bad2 = collections.Counter(), []
    small = [b for b in map(enc, pool) if len(b) < 900]; extra = [b'"', b"\\", b"\xed\xa0\x80", b"\xe2\x9f\xa8", b"\xf4\x90", b"\xc0", b"\xf0\x9f\x98\x80", b"\x00", b"\x7f", b"01", b"-", b".", b"e", b"true", b"nul", b"{", b"}", b"[", b"]", b",", b":", b" ", b"[" * 62, b'{"a":0,"a"', b"\n"]
    for i in range(N):
        b = rnd.choice(small)
        for _ in range(rnd.choice([1, 1, 2])):
            p = rnd.randrange(len(b) + 1); q = min(len(b), p + rnd.choice([0, 0, 1, 2, 5])); b = b[:p] + rnd.choice(extra + [b""] * 5 + [bytes([rnd.randrange(256)])] * 4) + b[q:]
        if rnd.random() < .15: b = b[:rnd.randrange(len(b) + 1)]
        want, at = pages.read(b); code, out, err = raw_run(["B/S", "ordinary", "program-stdin", str(len(b))], b)
        m = re.match(r"program: start document: .* at byte (\d+) \(", err, re.S); got = ("bad", int(m[1])) if m else ("ok", None)
        good = got[0] == want and (want == "ok" or got[1] == at); t2[want] += 1
        if m: t2[re.sub(r" at byte.*", "", err[25:], flags=re.S)[:40] if "repeated" not in err else "repeated member"] += 1
        if not good: bad2.append((want, at if want == "bad" else None, code, err[:200], b[:300]))
    print("byte strings", N, "disagreements", len(bad2), dict(t2))
    for b in bad2[:8]: print("DISAGREE", b)
    sys.exit(bool(bad or bad2))
