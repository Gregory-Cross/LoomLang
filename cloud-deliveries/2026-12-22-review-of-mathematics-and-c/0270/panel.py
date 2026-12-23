"""All systems, false certificates and shapes of the packet on the reference evaluator, against the recorded W, C, events,
activations and my own caps; the equations are checked directly.
usage: python3 -B panel.py EVALUATOR PACKET_FOLDER FROM TO   (records FROM..TO of SYSTEMS+FALSE+SHAPES, 0..670)"""
import json, re, subprocess, sys, time
from collections import Counter
from pathlib import Path
from ev import make, encode, run, nat
from caps import caps
DEBIT = re.compile(rb'"definition":"mul(?:Loop)?","event":"\w+","event_debit":\[(\d+),(\d+)\]')
LAST = re.compile(rb'"committed_pair":\[(\d+),(\d+)\],"committed_prefix_after":(\d+)')
CALL = re.compile(rb'"formals":\[[^\]]*\],"target":"(\w+)"')
def measure(exe, d, observer="ordinary"):
    """Stream the records: result, W, C, events, activations by definition."""
    raw = json.dumps(d, separators=(",", ":")).encode()
    p = subprocess.Popen([exe, d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    p.stdin.write(raw); p.stdin.close()
    w = c = n = 0; act = Counter({d["program"]["entry"]: 1}); size = 0; line = b""; mw = mc = 0
    for line in p.stdout:
        size += len(line)
        if b'"kind":"private-event"' in line:
            m = LAST.search(line); w, c, n = map(int, m.groups())
            x = DEBIT.search(line)
            if x: mw += int(x.group(1)); mc += int(x.group(2))
            if b'"event":"call"' in line: act[CALL.search(line).group(1).decode()] += 1
    err = p.stderr.read().decode(); code = p.wait()
    if code: return {"exit": code, "error": err[:300]}
    q = json.loads(line); r = q.get("projection", {}); return {"result": r.get("result", r.get("stop", q.get("report"))), "W": w, "C": c, "events": n, "act": act, "bytes": size, "mul": (mw, mc)}
def bits(x): return max(1, abs(x).bit_length())
def with_mul(m, A, b, n, cert):
    """The proposed arm: take away what mul and mulLoop paid in the real run, add two reads and one Mul row for every product."""
    pairs = [(r[j], cert[2][j]) for r in A for j in range(n)] + [(t, cert[1]) for t in b] if cert[0] == "solution" else [(r[j], y) for r, y in zip(A, cert[1]) for j in range(n)] + list(zip(cert[1], b))
    if len(pairs) != m["act"]["mul"]: return None
    W, C = m["W"] - m["mul"][0], m["C"] - m["mul"][1]
    for x, y in pairs: u, v = bits(x), bits(y); W += 2 + 4 * (u + v) + 8 * bits(2 * (u + v + 2)) + 2 * u * v; C += bits(x * y)
    return [W, C]
def holds(A, b, n, cert):
    m = len(A)
    if len(b) != m or any(len(r) != n for r in A): return False
    if cert[0] == "solution":
        d, z = cert[1], cert[2]; return d > 0 and len(z) == n and all(sum(r[j] * z[j] for j in range(n)) == d * b[i] for i, r in enumerate(A))
    y = cert[1]; return len(y) == m and all(sum(y[i] * A[i][j] for i in range(m)) == 0 for j in range(n)) and sum(y[i] * b[i] for i in range(m)) != 0
def value(x):
    """The author's JSON of a value (tuple and case are both arrays; a case starts with a string)."""
    return x if nat(x) else (x[0], x[1], value(x[2])) if x and isinstance(x[0], str) else [value(t) for t in x]
def rows(P):
    for f in sorted(P.glob("SYSTEMS-*.jsonl")) + [P / "FALSE.jsonl", P / "SHAPES.jsonl"]:
        for i, l in enumerate(f.read_text().splitlines()): yield f.name[:5], i, json.loads(l)
def show(v): return v[0] + "." + str(v[1]) + "(⟨⟩)"
if __name__ == "__main__":
    exe, P, lo, hi = sys.argv[1], Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    base = json.loads((P / "START-SOLUTION.json").read_text()); defs = base["program"]["definitions"]
    tot = Counter(); worst = {}; bad = []; big = (0,); t0 = time.time()
    for k, (kind, i, r) in enumerate(rows(P)):
        if not lo <= k < hi: continue
        if kind == "SYSTE":
            A, b, n, cert = r["A"], r["b"], r["n"], r["certificate"]
            if not holds(A, b, n, cert) or (cert[0] == "solution") != (r["kind"] == "consistent"): bad.append((k, "equations"))
            m = measure(exe, make(base, encode(A, b, n, cert)))
            want = {"result": "truth.1(⟨⟩)", "W": r["price"][0], "C": r["price"][1], "events": r["paid_events"]}
            if sum(m["act"].values()) != r["activations"]: bad.append((k, "activations"))
            nums = [cert[1]] + cert[2] if cert[0] == "solution" else cert[1]
            a = max([1] + [abs(t).bit_length() for row in A for t in row] + [abs(t).bit_length() for t in b]); kk = max([1] + [abs(t).bit_length() for t in nums])
            F, N, W, C, _, _ = caps(defs, len(A), n, a, kk)
            if [W, C] != r["bound"]: bad.append((k, "bound", W, C, r["bound"]))
            if m["W"] > W or m["C"] > C or m["events"] > N: bad.append((k, "over the cap"))
            fw = with_mul(m, A, b, n, cert)
            if fw != r["future_price"]: bad.append((k, "future price", fw, r["future_price"]))
            tot["future W"] += fw[0]; tot["future C"] += fw[1]
            for d, c in m["act"].items():
                if c > F[d]: bad.append((k, "activation cap", d, c, F[d]))
                worst[d] = max(worst.get(d, 0), c / F[d])
            tot["W/bound max x1000"] = max(tot["W/bound max x1000"], 1000 * m["W"] // W)
            for x in ("W", "C", "events"): tot[x] += m[x]
            if m["W"] > big[0]: big = (m["W"], m["C"], m["events"], k, len(A), n, m["bytes"])
        else:
            m = measure(exe, make(base, value(r["input"])))
            want = {"result": show(r["model_return"]), "W": r["price"][0], "C": r["price"][1]}
            if "paid_events" in r: want["events"] = r["paid_events"]
        tot[kind, m.get("result", "exit")] += 1; tot["evaluator bytes"] += m.get("bytes", 0)
        if any(m.get(x) != v for x, v in want.items()): bad.append((k, want, {x: m.get(x) for x in list(want) + ["error"]}))
        if k == lo:   # plant: the same record with W off by one must be seen
            print("plant noticed:", any(m.get(x) != v for x, v in dict(want, W=want["W"] + 1).items()))
    print("records", lo, hi, dict(tot)); print("largest (W, C, events, record, m, n, bytes)", big)
    print("activations / cap, worst by definition", {d: round(x, 2) for d, x in sorted(worst.items())}); print("differences", len(bad), bad[:5], "seconds", round(time.time() - t0))
