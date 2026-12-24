"""3,000 starts of my own through four evaluators. LIVE_EXE=... python3 -B compare.py N [first]

blind   written by a reader who saw only the page and editions 3 and 4
a, c    alive.py and count.py of DOT-0563
o       the OCaml evaluator with L, fitted here to the final edition 4 (merge.sh)"""
import collections, hashlib, json, sys
from concurrent.futures import ProcessPoolExecutor
import blind, gen, ocaml, side
FIELDS = "checks", "events", "paid", "largest_alive", "end"
RUN = dict(blind=blind.run, a=side.a, c=side.c, o=ocaml.run)
def norm(x): return json.loads(json.dumps({k: x[k] for k in FIELDS}))
def trial(d): z = side.c(d); return z["largest_alive"], z["paid"], [(s, v) for s, v, _ in z["events"]]
def make(i): d, r = gen.draw(i); return gen.grants(d, r, trial)
def last_calls(d):
    """sites of calls in last place of another definition"""
    out = set()
    for n, x in d["program"]["definitions"].items():
        todo = [r["body"] for r in x["rules"]] if "rules" in x else [x["root"]]
        while todo:
            s = todo.pop(); a = x["sites"][s]
            if a[0] == "let": todo.append(a[2])
            elif a[0] == "case_of": todo += [b for _, b in a[3]] + ([a[4]] if a[4] else [])
            elif a[0] == "call": out.add((n + "." + s, "jump" if a[1] == n else "other"))
    return dict(out)
def one(i):
    d = make(i); R, bad, n = {}, [], collections.Counter()
    for k, f in RUN.items():
        try: R[k] = norm(f(d))
        except Exception as e: R[k] = None; bad.append((i, k, "no answer", repr(e)[:160]))
    b = R["blind"] or R["c"]
    for k, x in R.items():
        if x and x != b: bad.append((i, k, [f for f in FIELDS if x[f] != b[f]]))
        n["runs", k] += x is not None
    n["checks"] += len(b["checks"]); n["events"] += len(b["events"])
    e = b["end"]; n["end", "result" if "result" in e else "no rule fits" if "failure" in e else "stop: " + (e["stop"].get("axis") or "planned " + d["context"]["schedule"]["after"])] += 1
    site = lambda s: d["program"]["definitions"][s.split(".")[0]]["sites"].get(s.split(".")[1]) if not s.endswith(".entry") else ["entry"]
    kind = last_calls(d); done = [s for s, _, ok in b["events"] if ok]; has = set()
    for s in done:
        a = site(s); has.add(a[1] if a[0] == "prim" else a[0])
        if s in kind: has.add({"jump": "a jump", "other": "last-place call of another"}[kind[s]])
    if side.zero_division(d): has.add("division by zero")
    if "blocks" in e and side.shared(e): has.add("a shared part in the answer")
    for h in has: n["starts with", h] += 1
    return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).digest(), bad, n
if __name__ == "__main__":
    N = int(sys.argv[1]); total, h, bad = collections.Counter(), hashlib.sha256(), []
    with ProcessPoolExecutor(4) as pool:
        for dig, b, n in pool.map(one, range(N), chunksize=20): h.update(dig); bad += b; total += n
    for k, v in sorted(total.items(), key=str): print(v, k if isinstance(k, str) else ": ".join(k))
    print("starts", N, "digest", h.hexdigest(), "differences", len(bad))
    for b in bad[:20]: print(b)
