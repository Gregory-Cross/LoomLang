"""The 207 uninterrupted starts with one operation in the draft, judged by the reviewer's own reading of the pages (prices.py). Compares ending, request,
paid pair, R, T, gamma, p, S, D, deficits and result. The 21 interruptions and 17 whole programs are NOT RUN. Also: does the TEXT of the draft agree with its cases?
Run: python3 -B starts.py FOLDER_OF_THE_DRAFT"""
import collections, json, pathlib, sys
from prices import bits, row
D = pathlib.Path(sys.argv[1]); ex = json.loads((D / "cases/checks.json").read_text())["examples"]
def value(pool, r):
    v = pool[r]
    return v if isinstance(v, int) else int(v[2][::-1], 2) if v[0] == "natural" else None
def judge(op, x, y, W, C):
    if x is None or y is None:
        w = sum(1 if v is None else bits(v) for v in (x, y)) + 1
        return dict(end="work" if W < w else "return", request=[w, 0], c=0, S=None)
    a, b, m = bits(x), bits(y), max(bits(x), bits(y)); p = bits(2 * (a + b + 2)); S = None; paired = False
    if op == "shl" and b >= bits(W) + 2: return dict(end="work", request=[None, None], S=[(1, 1)] * (a == 1) + [(a + 2 ** (b - 1), a + 2 ** b - 1)], cert=1, C=C)
    if op == "divmod":
        if y == 0: w, c, R, T, g, paired = a + b + 4, 3, 3, 0, 1, True
        elif a < b: R = a + 4; T, g, c, paired = 8 * p, 2 * R, R, True; w = a + b + R + T + g
        else:
            g, w = row("div", a, b); R, T, c = a + 4, b + 1 + 8 * p, 3 + bits(x // y) + bits(x % y); S = [(a + 4, a + 4)] if b == 1 else [(5, R)]
    else:
        g, w = row(op, a, b); L, U = (0, 1) if b == 1 else (2 ** (b - 1), 2 ** b - 1)
        c = {"mul": lambda: bits(x * y), "shl": lambda: a + y if x else 1, "shr": lambda: max(1, a - y), "and": lambda: bits(x & y), "or": lambda: bits(x | y), "xor": lambda: bits(x ^ y)}[op]()
        S = {"mul": lambda: [(1, 1), (m, m)] if min(a, b) == 1 else [(a + b - 1,) * 2, (a + b,) * 2],
             "shl": lambda: [(1, 2)] if a == b == 1 else [(1, 1)] * (a == 1) + [(a + L, a + U)], "shr": lambda: [(max(1, a - U), max(1, a - L))],
             "and": lambda: [(a, a)] if a == b else [(1, min(a, b))], "or": lambda: [(m, m)], "xor": lambda: [(m, m)] if a != b else [(1, max(1, a - 1))]}[op]()
        S = sorted(set(S)); R = T = None
    out = dict(request=[w, c], S=S, w=w, c=c, g=g, C=C)
    out["end"] = "work" if W < w else "construction" if C < c else "return"
    if out["end"] == "work" and not paired: out["request"] = [w, S[0][0] if len(S) == 1 and S[0][0] == S[0][1] else None]
    return out
def spans(s): return None if s is None else sorted([(k, k) for k in s.get("members", [])] + ([(s["point"],) * 2] if "point" in s else []) + ([(s["lower"], s["upper"])] if "lower" in s else []))
def compare(change=lambda j: j):
    kinds = collections.Counter(); bad = []
    for name, e in ex.items():
        if e["file"].startswith("starts/programs/") or "/programs/" in e["file"]: kinds["program, NOT RUN"] += 1; continue
        st = json.loads((D / "cases" / e["file"]).read_text()); sites = st["program"]["definitions"]["d"]["sites"]; op = sites["n0"][1]
        x, y = (value(st["pool"], st["admissions"][st["offered"][0]] if sites[k][0] == "local" else sites[k][1]) for k in sites["n0"][2])
        stop = st["context"]["schedule"]
        if isinstance(stop, dict): kinds["interruption, NOT RUN"] += 1; continue
        j = change(judge(op, x, y, st["grant"]["W"] - 3, st["grant"]["C"])); l = e["last"]; kinds[j["end"] + (" certified" if j.get("cert") else "")] += 1
        ok = e["outcome"] == j["end"] and l["request"] == j["request"] and (j["S"] is None or spans(l["S"]) == j["S"])
        if j["end"] == "return": ok = ok and e["paid"] == [j["request"][0] + 3, j["request"][1]] and e["linked"] == [j["request"], [st["grant"]["W"] - 3 - j["request"][0], st["grant"]["C"] - j["request"][1]]]
        else: ok = ok and e["paid"] == [3, 0]
        if "g" in j: ok = ok and l["price"]["gamma"] == j["g"]
        if "D" in l:
            im = sorted({(max(0, u - j["C"]), max(0, v - j["C"])) for u, v in j["S"]}); got = sorted({tuple(t) for t in l["D"]})
            ok = ok and im[0][0] == l["minimum"] and max(v for _, v in im) == max(v for _, v in got)
        if not ok: bad.append((name, j, l))
    return kinds, bad
kinds, bad = compare(); print(dict(kinds), "differences:", len(bad)); [print("  ", b) for b in bad[:5]]
def plant(j):
    if j["end"] == "return" and j["request"][1] > 1: j["request"] = [j["request"][0], j["request"][1] - 1]
    return j
print("plant (construction one less): differences:", len(compare(plant)[1]))
print("Where the draft's own cases contradict its text:")
a = [n for n, e in ex.items() if "p" in e["last"].get("price", {}) and "b" in e["last"]["price"] and e["last"]["price"]["p"] != bits(2 * (e["last"]["price"]["a"] + e["last"]["price"]["b"] + 2))]
print("  E4-c gives p = bits(2(a+b+2)) for every row; other p in", len(a), "starts, e.g.", a[:3])
a = [n for n, e in ex.items() if e["last"].get("row") == "divmod.zero" and "K" not in e["last"]["price"]]
print("  E4-e gives K and L to every division row; absent in", len(a), "starts, e.g.", a[:2])
a = [n for n, e in ex.items() if any(r["sweep"] in ("compare", "subtract") for s in e["last"].get("reads") or [] for r in s or [])]
print("  E4-e names one sweep `divisor`; the cases have `compare` and `subtract` in", len(a), "starts, e.g.", a[:2])
sys.exit(bool(bad))
