"""Standard output that takes only so many bytes: what stands is that beginning, nothing follows, all is given back, exit 3. Then the same with storage that fails too: the first status stays."""
import collections, sys, rc
from starve import CASES
count = collections.Counter()
for name in ("funded", "zero", "mul", "commit", "hold", "construction", "drawn1013", "drawn1037"):
    raw = CASES[name]; image, _ = rc.build(raw, "production"); frame = rc.offer(raw, "ordinary"); want = rc.run(image, frame)[1]; ends = [0]
    whole = {f: rc.run(image, frame, FAIL_AT=f, FAIL_ON=1)[1] for f in (0, 100, 118, 130)}   # what the same shortage writes on an endless output; starve.py judges it
    for l in want.splitlines(True): ends.append(ends[-1] + len(l))
    for at in sorted({max(0, e + d) for e in ends[:-1] for d in (-1, 0, 1, 700)} | {len(want) - 1}):
        if at >= len(want): continue
        for fail in (0, 100, 118, 130):
            code, out, err, live, log = rc.run(image, frame, log=True, OUT_LIMIT=at, FAIL_AT=fail, FAIL_ON=1); left = int(log[-1].split()[2])
            told = err.strip().splitlines()[-1]; good = code == 3 and len(out) <= at and whole[fail].startswith(out) and not rc.clean(live) and not left and (fail or (len(out) == at and told == "m1 child: record transport"))
            count[name, told, bool(good)] += 1
            if not good: print("BAD", name, at, fail, code, len(out), err[:200], rc.clean(live), left)
for k, v in sorted(count.items()): print(*k, v)
