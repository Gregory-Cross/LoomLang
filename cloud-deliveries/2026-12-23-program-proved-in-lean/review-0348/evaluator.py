"""The reference evaluator and the evaluator in Lean against the own interpreter and the enumeration of simple paths."""
import collections, random, subprocess, sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from mutate import battery
REF, LEAN, SC = os.environ["REF"], os.environ["LEAN"], os.environ["SC"]
run = build(PROGRAM); count = collections.Counter(); bad = []
def text(r):
    def f(v): return str(v) if type(v) is int else "⟨" + ",".join(map(f, v)) + "⟩" if type(v) is tuple else f"{v.n}.{v.t}({f(v.p)})"
    return f(r)
def reference(x, W, C):
    d = document(x, W, C).encode(); p = subprocess.run([REF, "R/r", "ordinary", "program-stdin", str(len(d))], input=d, capture_output=True)
    if p.returncode: return ("exit", p.returncode, p.stderr[:200])
    ls = p.stdout.splitlines(); last = json.loads(ls[-1])["projection"]; W = C = E = 0
    for l in ls:
        if b'"kind":"private-event"' in l:
            e = json.loads(l)
            if "commit" in e["terminal"]: W += e["event_debit"][0]; C += e["event_debit"][1]; E += 1
    if "result" in last: return ("return", last["result"], W, C, E)
    return ("cut", last["stop"]["axis"]) if "stop" in last else ("other", last)
some = []; kinds = collections.Counter()
for kind, x, truth in battery(33, 220, 6):
    r, W, C, E = run(x); k = (kind, text(r).split(".")[0], truth and truth[0])
    if kinds[k] < 22 and W < 16000: kinds[k] += 1; some.append((kind, x, truth, r, W, C, E))
some = some[:120]
for kind, x, truth in battery(35, 400, 0):                                 # true certificates in number
    r, W, C, E = run(x)
    if kind == "true" and W < 16000 and sum(q[2] == truth or q[2][0] == truth[0] for q in some if q[0] == kind) < 50: some.append((kind, x, truth, r, W, C, E))
for i, (kind, x, truth, r, W, C, E) in enumerate(some):
    got = reference(x, W, C); count[f"reference, exact grant: {kind}, {'accepts' if decode(r) else 'refuses'}"] += 1
    if got != ("return", text(r), W, C, E): bad.append((x, got, text(r), W, C, E))
    if kind == "true":
        count["reference answers against enumeration, truth " + truth[0]] += 1
        if decode(r) != truth: bad.append((x, "truth", truth))
    if i % 4 == 0:
        a, b = reference(x, W - 1, C), reference(x, W, C - 1) if C else ("cut", "construction"); count["one unit less, two runs"] += 1
        if a != ("cut", "work") or b != ("cut", "construction"): bad.append((x, a, b))
# Lean: many documents, in portions
def lean(rows):
    f = SC + "/lean.jsonl"; open(f, "w").write("\n".join(document(x, W, C) for x, r, W, C, E in rows) + "\n")
    p = subprocess.Popen([LEAN, f], stdout=subprocess.PIPE)
    for (x, r, W, C, E), l in zip(rows, p.stdout, strict=True):
        o = json.loads(l)["ordinary"]; got = o["run"]["end"].get("result"), o["run"]["balances"], len(o["run"]["events"])
        count["Lean, exact grant: " + ("accepts" if decode(r) else "refuses")] += 1
        if got != (text(r), [0, 0], E): bad.append((x, got, text(r), W, C, E))
    assert p.wait() == 0
rows = [(x, *run(x)) for _, x, _ in itertools.islice(battery(34, 200, 8), 1600)]
for i in range(0, len(rows), 200): lean(rows[i:i+200])
print("\n".join(f"{v:6} {k}" for k, v in sorted(count.items()))); print("differences", len(bad), bad[:2])
