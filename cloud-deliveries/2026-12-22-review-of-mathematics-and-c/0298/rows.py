"""Sum the debits of every private event by operation while streaming, and compare with PRICES.json.
usage: python3 -B rows.py EVALUATOR PROGRAM.json PRICES.json [LARGEST_N=5]"""
import collections, json, re, subprocess, sys, time
import start
exe, prog, prices = sys.argv[1:4]; top = int(sys.argv[4]) if len(sys.argv) > 4 else 5
ev = re.compile(rb'"event":"([a-z.-]+)","event_debit":\[(\d+),(\d+)\]')
want = {r["n"]: r for r in json.load(open(prices))}
for n in range(1, top + 1):
    doc = start.build(prog, n, 10**7, 10**7); raw = json.dumps(doc, separators=(",", ":")).encode(); t = time.time()
    q = subprocess.Popen([exe, "E3/Perm", "ordinary", "program-stdin", str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    q.stdin.write(raw); q.stdin.close(); rows = collections.defaultdict(lambda: [0, 0, 0]); size = other = 0; last = b""
    for line in q.stdout:
        size += len(line); last = line
        if b'"kind":"private-event"' in line:
            m = ev.search(line)
            if not m: other += 1; continue
            r = rows[m[1].decode()]; r[0] += 1; r[1] += int(m[2]); r[2] += int(m[3])
    q.wait(); tot = [sum(r[i] for r in rows.values()) for i in range(3)]; rows = {k: rows[k] for k in sorted(rows)}
    res = start.value(json.loads(last)["projection"]["result"])
    print(n, "events, W, C", tot, "bytes", size, "seconds", round(time.time()-t, 1), "unread", other, "matches", sum(c for _, c in res), "types", len(res), end=" ")
    if n in want:
        w = want[n]; bad = json.loads(json.dumps(w["rows"])); bad["add"][1] += 1
        print("rows equal PRICES.json:", rows == w["rows"], "totals:", tot == [w["paid_events"], w["W"], w["C"]], "plant seen:", rows != bad)
    else: print(rows, sorted(res))
