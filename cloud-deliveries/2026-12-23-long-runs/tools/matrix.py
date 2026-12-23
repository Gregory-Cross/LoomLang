"""matrix.py OUT.jsonl KIND SIZE... : seconds of processor, highest memory and record of both sides, and the record's bytes for each kind of event.
--only-evaluator leaves the compiled side out."""
import collections, json, re, sys
import long_programs as programs, rig
KIND = re.compile(rb'"event":"([a-z-]+)"')
args = [a for a in sys.argv[1:] if a[:2] != "--"]
for n in map(int, args[2:]):
    d = programs.raw(programs.make(args[1], n))
    e = rig.evaluator(d)
    row = dict(kind=args[1], n=n, start=len(d), events=e["lines"] - 1, evaluator={k: e[k] for k in ("exit", "cpu", "rss", "bytes", "err")})
    if "--only-evaluator" not in sys.argv:
        c = rig.compiled(rig.image(d), d)
        row.update(compiled={k: c[k] for k in ("exit", "cpu", "rss", "bytes", "err")}, equal=c["sha256"] == e["sha256"], live=c["live"])
        kinds = collections.defaultdict(lambda: [0, 0])

        def count(line):
            m = KIND.search(line)
            k = kinds[m[1].decode() if m else "projection" if b'"public-projection"' in line else "?" ]
            k[0] += 1; k[1] += len(line) + 1
        rig.compiled(rig.image(d), d, f=count)
        row["kinds"] = kinds
    with open(args[0], "a") as f:
        f.write(json.dumps(row) + "\n")
    print(args[1], n, row["events"], row.get("equal"), row["evaluator"], row.get("compiled"), dict(row.get("kinds", {})), flush=True)
