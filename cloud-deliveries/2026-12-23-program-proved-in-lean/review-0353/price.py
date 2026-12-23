"""Prices: my interpreter against both evaluators at the exact grant, one unit less, and the author's tables and bounds.
Then the two families at ten million work, every k."""
import csv, random, subprocess, time
from collections import Counter
from common import *
from attack import mutants
EV, LEAN = SCRATCH + "/refev/evaluator", SCRATCH + "/E3/.lake/build/bin/e3run"
def ocaml(doc):
    raw = doc.encode(); p = subprocess.run([EV, "R/t", "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=120)
    if p.returncode: return "tool error", p.stderr[:200]
    r = json.loads(p.stdout[p.stdout.rfind(b"\n", 0, len(p.stdout) - 1) + 1:])["projection"]
    if "result" in r: # balance after the last paid event
        i = p.stdout.rfind(b'"committed_pair":'); return r["result"], json.JSONDecoder().raw_decode(p.stdout[i + 17:i + 80].decode())[0]
    return "stop", r["stop"]["axis"]
def lean(docs):
    fn = SCRATCH + "/r0353/starts.jsonl"; open(fn, "w").write("\n".join(docs) + "\n")
    p = subprocess.Popen([LEAN, fn], stdout=subprocess.PIPE)
    for l in p.stdout:
        i = l.rfind(b',"end":{'); e = json.JSONDecoder().raw_decode(l[i + 7:].decode())[0]
        j = l.rfind(b'"balances":['); b = json.loads(l[j + 11:l.index(b"]", j) + 1])
        yield (e["result"], b) if e["kind"] == "return" else (e["kind"], e.get("axis"))
    assert p.wait() == 0
def bound(v, m, width=None):
    """PRICE-PROOF.md as written: b from d, a0, row fields, L+1; B also x, y and the convergents reached."""
    d, x, y, mode, a0, per = v; bits = lambda n: bl(n) if type(n) is int else 1
    rows = [r for r in per if type(r) is tuple] if type(per) is tuple else []; L = len(per) if type(per) is tuple else 0
    b = max(map(bits, [d, a0, L + 1, 1] + [f for r in rows for f in r])); B = max(b, bits(x), bits(y))
    A, A1, Q, Q1, c = 1, 0, 0, 1, a0
    if type(a0) is int and all(len(r) == 3 and type(r[2]) is int for r in rows):
        for r in rows: A, A1, Q, Q1, c = c * A + A1, A, c * Q + Q1, Q, r[2]
        B = max(B, bl(A), bl(Q))
    if type(d) is int and mode in (0, 2) and L % 2: B = max(B, bl(2 * A * A + 1))
    U = lambda t: 103 + 79 * (t + 2); H = 2 * B + 4; E = 594 + 680 * L + (2 + 7 * L) * U(b) + 4 * U(B)
    return E * (5 * H + 4 + 4 * bl(4 * H + 4)), E * (H + 1), E
def main():
    t0 = time.time(); doc = load(); m = Machine(doc); rnd = random.Random(1); n = Counter()
    # the author's table
    rows = [r for r in csv.DictReader(open(PKG + "/TABLE-ACTUAL.csv"))]
    for r in rows:
        d = int(r["d"])
        if r["status"] == "square": assert isqrt(d) ** 2 == d; n["table square"] += 1; continue
        a, b = certs(d); assert (int(r["x"]), int(r["y"]), int(r["period"])) == (a[1], a[2], len(a[5]))
        assert (r["negative_status"] == "exists") == (minus(d) is not None)
        for v, s in ((a, "plus"), (b, "sister")):
            m.run(v); assert [m.W, m.C, m.E] == [int(r[q + "_" + s]) for q in "WCE"]; n["table prices"] += 1
            bo = bound(v, m); assert m.W <= bo[0] and m.C <= bo[1] and m.E <= bo[2]; n["bound holds, accepted"] += 1
    # evaluators
    good = [v for d in range(2, 80) if isqrt(d) ** 2 != d for v in certs(d)]; bad = []
    for v in good: bad += [w for _, w in rnd.sample(list(mutants(v, rnd)), 8)]
    docs, want = [], []
    for v in good + bad:
        r = show(m.run(v)); bo = None
        docs.append(document(doc, v, m.W, m.C)); want.append((r, [0, 0]))
        docs.append(document(doc, v, m.W - 1, m.C)); want.append(("cut", "work"))
        docs.append(document(doc, v, m.W, m.C - 1)); want.append(("cut", "construction"))
        if type(v) is tuple and len(v) == 6 and type(v[3]) is int and v[3] < 8:
            bo = bound(v, m); assert m.W <= bo[0] and m.C <= bo[1] and m.E <= bo[2], v; n["bound holds, any"] += 1
    for g, w in zip(lean(docs), want, strict=True):
        assert g == w or (w[0] == "cut" and g[0] == "cut"), (g, w); n["Lean evaluator " + (g[0] if g[0] != "cut" else f"cut {w[1]} short -> {g[1]}")] += 1
    pick = list(range(len(good))) [:60] + rnd.sample(range(len(good), len(good) + len(bad)), 90)
    for i in pick:
        for j in range(3 if i % 3 == 0 else 1):
            g = ocaml(docs[3 * i + j]); w = want[3 * i + j]
            if w[0] == "cut": assert g[0] == "stop", g
            else: assert g[0] == w[0] and g[1] == [int(json.loads(docs[3 * i])["grant"][q]) for q in "WC"], (g, w)
            n["reference evaluator " + g[0] + ("" if g[0] != "stop" else f" ({w[1]} short) {g[1]}")] += 1
    for k, c in sorted(n.items()): print(k, c)
    v = certs(2)[0]
    for k in (3, 1 << 1000, 1 << 200000):      # mode is in no width of the bound
        w = v[:3] + (k,) + v[4:]; r = m.run(w); bo = bound(w, m); print("mode of", bl(k), "bits:", r, "W", m.W, "C", m.C, "stated ceiling W", bo[0], "holds" if m.W <= bo[0] else "FAILS")
    k = 1 << 60000; w = v[:3] + (k,) + v[4:]; r = show(m.run(w)); W, C = m.W, m.C; g = next(lean([document(doc, w, W, C)]))
    print("  mode 2^60000 in the Lean evaluator:", g, "at W", W, "against the ceiling", bound(w, m)[0]); assert g == (r, [0, 0])
    # families
    for sign in (1, -1):
        m = Machine(doc, 10_000_000); fit = []
        for k in range(1, 817):
            d = (1 << 2 * k) + sign; a = isqrt(d)
            if a * a >= d: continue
            r = 1 << k
            v = (d, 2 * r * r + 1, 2 * r, 0, a, ((r, 1, 2 * r),)) if sign > 0 else (d, r, 1, 0, r - 1, ((r - 1, 2 * r - 2, 1), (r - 1, 1, 2 * r - 2)))
            if k > 1 and k < 12: assert v[1:3] == plus(d) and v[4:] == evidence(d)
            try:
                assert show(m.run(v)) == "pell.0(⟨⟩)"; fit.append(k); last = (m.W, m.C, m.E)
            except Cut: pass
        print(f"family 2^(2k){sign:+d}: fits {len(fit)} values, first {fit[0]}, last {fit[-1]}, W C E {last}, gapless {fit == list(range(fit[0], fit[-1] + 1))}")
    print("seconds", round(time.time() - t0), file=sys.stderr)
if __name__ == "__main__": big(main)
