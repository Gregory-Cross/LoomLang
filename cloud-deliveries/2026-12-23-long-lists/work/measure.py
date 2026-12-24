"""measure.py EVALUATOR SIZES [NAMES|'' [trial]]: price, events, and size of the record, streamed, never kept."""
import json, re, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
import kit, programs
sys.setrecursionlimit(10000)
def reference(exe, doc):
    data = kit.raw(doc)
    p = subprocess.Popen([exe, "LL/t", "ordinary", "program-stdin", str(len(data))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    threading.Thread(target=lambda: (p.stdin.write(data), p.stdin.close()), daemon=True).start()
    size = lines = events = 0; widest = 0; pair = None; last = b""
    for line in p.stdout:
        size += len(line); lines += 1; widest = max(widest, len(line)); last = line
        if b'"kind":"private-event"' in line:
            events += 1; pair = line
    err = p.stderr.read().decode(); p.wait()
    if p.returncode: raise SystemExit(f"refused: {err[:300]}")
    paid = json.loads(re.search(rb'"committed_pair":(\[\d+,\d+\])', pair).group(1))
    return {"result": json.loads(last)["projection"], "W": paid[0], "C": paid[1], "events": events, "lines": lines, "bytes": size, "widest": widest}
def one(name, n, exe, profile="a3b-pair", table=programs.PROGRAMS):
    defs, ch, inp, ans = table[name]
    if callable(defs): defs = defs(n)
    r = reference(exe, kit.start(defs, "main", inp(n), 10**12, 10**12, ch, profile))
    want = ans(n); want = want if type(want) is int else programs.show(want)
    assert r["result"].get("result") == want, (name, n, str(r["result"])[:200])
    del r["result"]; return {"program": name, "n": n, **r}
if __name__ == "__main__":
    exe, sizes = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]
    trial = len(sys.argv) > 4 and sys.argv[4] == "trial"
    table, prof = (programs.WITH_PUT, "x-put-pair") if trial else (programs.PROGRAMS, "a3b-pair")
    names = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] else list(table)
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(lambda a: one(*a, exe, prof, table), [(p, n) for p in names for n in sizes]):
            print(json.dumps(r), flush=True)
