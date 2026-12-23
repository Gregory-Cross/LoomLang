"""The dearest panel system at its exact price and one below, both observers; the smallest accepted inputs; inputs whose stored choice disagrees with the program.
usage: python3 -B edges.py EVALUATOR PACKET_FOLDER"""
import json, re, sys
from pathlib import Path
from ev import make, encode, run, COUNT
exe, P = sys.argv[1], Path(sys.argv[2]); base = json.loads((P / "START-SOLUTION.json").read_text())
PAIR = re.compile(rb'"committed_pair":\[(\d+),(\d+)\],"committed_prefix_after":(\d+)')
def end(d, obs="ordinary"):
    code, out, err = run(exe, d, obs)
    if code: return "exit %d %s" % (code, err.strip()[:160])
    q = json.loads(out[out.rfind(b"\n", 0, len(out) - 1) + 1:])
    if q["kind"] == "pre-entry": return "pre-entry " + q["report"]["cause"]
    return q["projection"].get("result") or "stop " + q["projection"]["stop"]["axis"], tuple(map(int, PAIR.findall(out)[-1])), "%d bytes" % len(out)
rec = [json.loads(l) for f in sorted(P.glob("SYSTEMS-*.jsonl")) for l in f.read_text().splitlines()]
for kind in ("consistent", "inconsistent"):
    r = max((x for x in rec if x["kind"] == kind), key=lambda x: x["price"][0]); W, C = r["price"]; v = encode(r["A"], r["b"], r["n"], r["certificate"])
    for g in ((W, C), (W - 1, C), (W, C - 1), (W - 1, C - 1)): print("dearest", kind, "id", r["id"], g, [end(make(base, v, *g), o) for o in ("ordinary", "linked-exact")])
for name, v in (("empty system, solvable", [0, 0, [], [], ("certificate", 0, [1, []])]), ("0 = 1 without unknowns, NOT solvable", encode([[]], [1], 0, ("row", [1]))), ("2x = 1, solvable over Q, not over Z", encode([[2]], [1], 1, ("solution", 2, [1])))): print(name, end(make(base, v)))
v = encode([[2]], [1], 1, ("solution", 2, [1]))
print("pool writes signed with count 3:", end(make(base, v, counts=dict(COUNT, signed=3))))
print("pool writes number 2 of signed/2:", end(make(base, [1, 1, [[("signed", 2, 2)]], v[3], v[4]])))
print("program and pool both signed/3, value signed.2(2):", end(make(base, [1, 1, [[("signed", 2, 2)]], v[3], v[4]], counts=dict(COUNT, signed=3), declarations=[["signed", 3], ["certificate", 2]])))
print("undeclared choice mine/2:", end(make(base, [1, 1, [[("mine", 0, 2)]], v[3], v[4]], counts=dict(COUNT, mine=2))))
