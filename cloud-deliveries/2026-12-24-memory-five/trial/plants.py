"""Planted faults. usage: plants.py COUNTER.py SHELF.out SET.out DRAWN.out   Each line of PLANTS changes the counter's text in one place; how many runs of each set notice?
(A change of the counter shows as well as one of the evaluator whether the sets tell the two rules apart.)"""
import json, subprocess, sys, tempfile, pathlib
from concurrent.futures import ThreadPoolExecutor
PLANTS = {
 "unchanged": [],
 "a last call of another definition keeps its caller": [("            if s[0] == 'call':\n", "            if s[0] == 'call':\n                last = last and s[1] == f.d\n")],
 "only the entry's own last call keeps its caller": [("            if s[0] == 'call':\n", "            if s[0] == 'call':\n                last = last and (s[1] == f.d or len(calls) > 1)\n")],
 "names of waiting calls are free": [("1 + len(places(f)) - len(vs))", "1)"), ("s = v + len(calls) + n + g", "s = v + len(calls) + g")],
 "what a waiting call has ready isn't counted": [("1 + len(places(f)) - len(vs))", "1 + len(f.names))")],
 "a shared value counts at each place": [("sum(map(cells, seen))", "sum(map(cells, seen)) + sum(map(cells, held)) - sum(map(cells, set(held)))")],
 "a slot doesn't keep its value": [("        todo = set(chain", "        break\n        todo = set(chain")],
 "a rule's variable is no owner": [("return [n[1] for n in f.names]", "return [n[1] for n in f.names if not ('.r' in n[0] and n[0].count('.') == 2)]")],
 "a branch's name is no owner": [("return [n[1] for n in f.names]", "return [n[1] for n in f.names if not n[0].rsplit('.', 1)[1].startswith('b')]")],
 "a name lives to the end of its call": [("f.k.pop(); f.names.pop(); continue", "f.k.pop(); continue")],
 "the greatest itself is refused": [("s <= L", "s < L"), ("if s > L", "if s >= L")],
 "room is named before construction": [("        if c > C: raise Stop('construction')\n", ""), ("        if hit and after == 'hold'", "        if c > C: raise Stop('construction')\n        if hit and after == 'hold'")],
 "a request that is stopped at hold isn't in the greatest": [("            largest = max(largest, s)\n", "            largest = max(largest, 0 if hit and after == 'hold' else s)\n")],
 "a call that no rule fits asks for nothing": [("                event(f.d, o, 1, 0, 0 if last", "                try: enter(s[1], vs); fits = True\n                except Stop: fits = False\n                event(f.d, o, 1, 0, 0 if last or not fits")],
 "a division forms one value": [("V('n', q), V('n', r)", "V('n', q, (), False), V('n', r, (), False)")],
 "a dividend divided by zero is let go": [("(ZERO, X))", "(ZERO, V('n', X.x, (), False)))")],
 "a formed zero counts nothing": [("def bits(x): return x.bit_length() or 1", "def bits(x): return x.bit_length() or 1"), ("0 if not formed else bits(x)", "0 if not formed else x.bit_length()")],
}
def one(job):
    name, text, f = job; rows = [json.loads(l) for l in open(f, encoding="utf-8")]
    with tempfile.NamedTemporaryFile("w", suffix=".py") as t:
        t.write(text); t.flush()
        p = subprocess.run([sys.executable, t.name], input="".join(json.dumps(r["start"]) + "\n" for r in rows), capture_output=True, text=True)
    out = [json.loads(l) for l in p.stdout.splitlines()]
    return "broke" if len(out) != len(rows) else sum(any(r["got"][k] != b.get(k) for k in ("end", "largest", "checks", "paid", "events")) for r, b in zip(rows, out))
src = pathlib.Path(sys.argv[1]).read_text(); jobs = []
for name, edits in PLANTS.items():
    t = src
    for a, b in edits: assert t.count(a) == 1, (name, a, t.count(a)); t = t.replace(a, b)
    jobs += [(name, t, f) for f in sys.argv[2:]]
with ThreadPoolExecutor(4) as ex: got = list(ex.map(one, jobs))
print(f"{'runs that differ, planted change':<58}{'shelf':>7}{'set':>7}{'drawn':>7}"); k = len(sys.argv) - 2
for i, name in enumerate(PLANTS): print(f"{name:<58}" + "".join(f"{x:>7}" for x in got[i * k:i * k + k]))
