"""weight.py EVALUATOR: which members of the lines take the room, in the table program at n = 64 (trial profile)."""
import collections, json, subprocess, sys, kit, programs as P
def rows(defs, ch, x, prof):
    d = kit.raw(kit.start(defs, "main", x, 10**9, 10**9, ch, prof))
    return subprocess.run([sys.argv[1], "LL/t", "ordinary", "program-stdin", str(len(d))], input=d, capture_output=True).stdout.splitlines()
for name, tab, prof in (("sum-list", P.PROGRAMS, "a3b-pair"), ("table-put", P.WITH_PUT, "x-put-pair")):
    defs, ch, inp, _ = tab[name]; c = collections.Counter(); all_ = 0; put = []
    for l in rows(defs, ch, inp(64), prof):
        r = json.loads(l); all_ += len(l) + 1
        if r.get("event") == "put": put.append(len(l))
        for k, v in r.items(): c[k] += len(kit.raw(v)) + len(k) + 4
    print(name, all_, "bytes;", ", ".join(f"{k} {100 * v / all_:.0f}%" for k, v in c.most_common(6)), f"; lines of put {min(put)} to {max(put)} bytes" if put else "")
