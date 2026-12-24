"""room.py TREE WORK : for the tree with the seven patches: the depth that a1_bundle.deepest computes for programs with drivers, from mingw's frames at -O0.
Checked with gate.py's own walk: that many frames fit in the room of the stack, and one more doesn't, unless no chain of calls is longer. At least 64."""
import json, sys
sys.setrecursionlimit(100000)
import gate as image                                                                                 # noqa: E402
from gate import a1_bundle as A, a1_emit, draw
found, bad = [], []
for seed in range(1, 121):
    raw = a1_emit.written(draw.make(seed))
    called = A.generated(raw)
    if not any(f.startswith("group_") for f in called):
        continue
    units, _ = A.bundle(raw, "production", None, 0)
    code, sizes = image.functions(image.WORK / ("r%d" % seed), units, units["program.c"].decode(), "-O0")
    depth, room = A.deepest(sizes, called), A.STACK_RESERVE - A.STACK_MARGIN - A.PROBE_BOUNDARY
    here, more = image.deepest(sizes, code, depth), image.deepest(sizes, code, depth + 1)
    if not (depth >= 64 and here <= room and (more > room or more == here) and here == A.stack_walk(sizes, called, depth)[0]):
        bad.append([seed, depth, here, more, room])
    _, meta = A.finish(raw, "production", None, sizes, 0)
    if meta["stack"]["D"] != depth or meta["B"] != here:
        bad.append([seed, "manifest"])
    found.append(depth)
print(json.dumps(dict(programs=len(found), depth=[min(found), sorted(found)[len(found) // 2], max(found)], bad=bad[:5])))
sys.exit(bool(bad))
