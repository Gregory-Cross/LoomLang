"""Writes set.json (digests and counts) and its digest into run.py, after the page, the descriptor, documents or expected answers have changed on purpose.

  python3 -B seal.py "why the set changes"

The set must stand in its place, with EDITION.md and descriptor.json one folder up, and every sentence of that page must be in sentences.jsonl.
A set that load() refuses isn't sealed; set.json stays as it was. Beyond that it judges nothing: whoever seals answers for the change, and a reviewer reads the difference of expected.jsonl and set.json. It prints what changed."""
import collections, json, re, sys
from pathlib import Path
import run, sentences

HERE = Path(__file__).resolve().parent


def main(argv):
    if len(argv) != 1 or not argv[0].strip():
        raise SystemExit(__doc__)
    rows = [json.loads(line) for line in open(HERE / "expected.jsonl", encoding="utf-8")]
    before = json.loads((HERE / "set.json").read_text(encoding="utf-8")) if (HERE / "set.json").exists() else {}
    try:
        edition = {n: run.sha((HERE.parent / n).read_bytes()) for n in ("EDITION.md", "descriptor.json")}
    except OSError as e:
        raise SystemExit("not sealed: %s must stand one folder up" % e.filename)
    if sentences.main([str(HERE.parent / "EDITION.md")]):
        raise SystemExit("not sealed: sentences.jsonl doesn't fit the page")
    files = ("compiled.json", "expected.jsonl", "records-decided.jsonl.gz", "records-today.jsonl.gz", "sentences.jsonl",
             *sorted("linux/" + p.name for p in (HERE / "linux").iterdir()))
    top = dict(why=argv[0], edition=edition, documents=len(rows), endings={rule: dict(sorted(collections.Counter(e["ending"] for r in rows for e in r[rule].values()).items())) for rule in run.RULES},
               files={n: run.sha((HERE / n).read_bytes()) for n in files})
    raw = (json.dumps(top, indent=1, ensure_ascii=False) + "\n").encode()
    text = (HERE / "run.py").read_bytes().decode()
    new, n = re.subn(r'(?m)^SEAL = "[^"]*"', 'SEAL = "%s"' % run.sha(raw), text)
    if n != 1:
        raise SystemExit("not sealed: run.py has no line SEAL")
    old = (HERE / "set.json").read_bytes() if before else b""
    (HERE / "set.json").write_bytes(raw)
    try:
        run.load(HERE, run.sha(raw))
    except run.Damaged as e:
        (HERE / "set.json").write_bytes(old)
        raise SystemExit("not sealed: %s" % e)
    (HERE / "run.py").write_bytes(new.encode())
    for part in ("edition", "files"):
        for name in sorted(top[part].keys() | before.get(part, {}).keys()):
            if top[part].get(name) != before.get(part, {}).get(name):
                print("changed:", name)
    for k in ("documents", "endings"):
        print(k, before.get(k), "->", top[k])
    print("sealed", run.sha(raw))


if __name__ == "__main__":
    main(sys.argv[1:])
