"""Compare records written by hand with each other and with evaluate.py, byte for byte. Run: python3 -B compare.py FOLDER ...

Each FOLDER has files NAME-OBSERVER.jsonl. NAME is a start of ../cases/starts.
"""
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cases"))
import evaluate


def differences(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                yield "%s/%s only in the %s" % (path, k, "hand's" if k in a else "program's")
            else:
                yield from differences(a[k], b[k], path + "/" + k)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            yield from differences(x, y, "%s/%d" % (path, i))
    elif a != b or type(a) != type(b):
        yield "%s hand %s program %s" % (path, json.dumps(a, ensure_ascii=False)[:120], json.dumps(b, ensure_ascii=False)[:120])


def main(folders):
    starts = {p.stem: p for p in (HERE.parent / "cases/starts").glob("*/*.json")}
    total = 0
    for folder in map(Path, folders):
        same = files = lines = 0
        for f in sorted(folder.glob("*.jsonl")):
            name, observer = next((f.stem[:-len(o) - 1], o) for o in ("ordinary", "linked-exact") if f.stem.endswith("-" + o))
            _, mine = evaluate.run(json.loads(starts[name].read_text(encoding="utf-8")), observer)
            hand, files = f.read_bytes(), files + 1
            lines += len(mine)
            if hand == "".join(x + "\n" for x in mine).encode():
                same += 1
                continue
            theirs = hand.decode().splitlines()
            print("%s/%s: %d lines, program %d" % (folder.name, f.stem, len(theirs), len(mine)))
            for n, (x, y) in enumerate(zip(theirs, mine), 1):
                if x != y:
                    for d in list(differences(json.loads(x), json.loads(y)))[:6] or ["order or spacing"]:
                        print("  line %d %s" % (n, d))
        total += files - same
        print("%s: %d of %d records equal the program's byte for byte (%d lines)" % (folder.name, same, files, lines))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
