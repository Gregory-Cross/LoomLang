"""Writes set.json (digests and counts) and its digest into run.py, after documents or expected answers have changed on purpose.

  python3 -B seal.py "why the set changes"

It judges nothing: whoever seals answers for the change, and a reviewer reads the difference of expected.jsonl and set.json. It prints what changed."""
import collections, json, re, sys
from pathlib import Path
import run

HERE = Path(__file__).resolve().parent


def main(argv):
    if len(argv) != 1 or not argv[0].strip():
        raise SystemExit(__doc__)
    rows = [json.loads(line) for line in open(HERE / "expected.jsonl", encoding="utf-8")]
    before = json.loads((HERE / "set.json").read_text(encoding="utf-8")) if (HERE / "set.json").exists() else {}
    files = ("compiled.json", "expected.jsonl", "records-decided.jsonl.gz", "records-today.jsonl.gz", "sentences.jsonl")
    top = dict(why=argv[0], documents=len(rows), endings={rule: dict(sorted(collections.Counter(e["ending"] for r in rows for e in r[rule].values()).items())) for rule in run.RULES},
               files={n: run.sha((HERE / n).read_bytes()) for n in files})
    raw = (json.dumps(top, indent=1, ensure_ascii=False) + "\n").encode()
    (HERE / "set.json").write_bytes(raw)
    text = (HERE / "run.py").read_bytes().decode()
    new, n = re.subn(r'(?m)^SEAL = "[^"]*"', 'SEAL = "%s"' % run.sha(raw), text)
    assert n == 1, "run.py has no line SEAL"
    (HERE / "run.py").write_bytes(new.encode())
    run.load(HERE, run.sha(raw))
    for k in ("documents", "endings"):
        print(k, before.get(k), "->", top[k])
    print("sealed", run.sha(raw))


if __name__ == "__main__":
    main(sys.argv[1:])
