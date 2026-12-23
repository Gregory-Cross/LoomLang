"""certify.py on the texts that an older writer prints.  python older.py REPOSITORY_OF_THAT_COMMIT   (its machine/ folder is used, nothing else)"""
import collections, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(Path(sys.argv[1]) / "compiler/m2/machine"), str(HERE), str(HERE.parent / "certify")]
import a1_emit, certify, programs, random_starts
seen = collections.Counter()
for d in [f(v) for f in programs.ALL for v in (0, 1, 2, 3)] + [random_starts.make(s, ["add", "sub", "compare"], "a3b-pair") for s in range(1, 301)]:
    try:
        c = a1_emit.emit((json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n").encode(), "production")[0]
    except (ValueError, KeyError):
        seen["writer refuses"] += 1
        continue
    ok, why = certify.check(d, c)
    seen["accepted" if ok else "refused: " + why] += 1
print(Path(sys.argv[1]).name, dict(seen))
