"""big.py RUST SIZES: only result and price, with the evaluator of contrib/evaluator-rust."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import kit, programs
def one(name, n):
    defs, ch, inp, ans = programs.PROGRAMS[name]
    if callable(defs): defs = defs(n)
    p = subprocess.run([sys.argv[1]], input=kit.raw(kit.start(defs, "main", inp(n), 10**15, 10**15, ch)), capture_output=True)
    r = json.loads(p.stdout); want = ans(n)
    assert str(r["result"]) == (str(want) if type(want) is int else programs.show(want)), (name, n, str(r)[:200])
    r.pop("result"); return {"program": name, "n": n, **r}
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(lambda a: one(*a), [(p, int(n)) for p in programs.PROGRAMS for n in sys.argv[2].split(",")]): print(json.dumps(r), flush=True)
