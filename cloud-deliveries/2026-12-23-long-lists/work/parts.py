"""parts.py EVALUATOR N: work and construction by definition, for the ways to write the table."""
import collections, json, subprocess, sys
import kit, programs
n = int(sys.argv[2])
for name, tab, prof in [(k, programs.PROGRAMS, "a3b-pair") for k in ("table-list", "table-tree", "table-tree-waiting", "table-tree-ways")] + [("table-put", programs.WITH_PUT, "x-put-pair")]:
    if name == "table-list" and n > 64: continue
    defs, ch, inp, _ = tab[name]; defs = defs(n) if callable(defs) else defs
    d = kit.raw(kit.start(defs, "main", inp(n), 10**12, 10**12, ch, prof))
    p = subprocess.Popen([sys.argv[1], "LL/t", "ordinary", "program-stdin", str(len(d))], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    p.stdin.write(d); p.stdin.close(); sums = collections.defaultdict(lambda: [0, 0, 0])
    for line in p.stdout:
        r = json.loads(line)
        if r["kind"] == "private-event":
            t = sums[r["definition"]]; t[0] += r["event_debit"][0]; t[1] += r["event_debit"][1]; t[2] += 1
    print(name, n, dict(sums))
