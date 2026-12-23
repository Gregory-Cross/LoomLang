"""Writes set.json (digests and counts) and its digest into run.py, after the page, the descriptor, documents or expected answers have changed on purpose.

  python3 -B seal.py "why the set changes" [OLD]      seals, and prints what changed
  python3 -B seal.py compare OLD                      prints the same and writes nothing; for the second person

OLD is this folder as it was sealed before, for example from the repository. Without it only the names of the changed files can be printed.
The set must stand in its place, with EDITION.md and descriptor.json one folder up, and every sentence of that page must be in sentences.jsonl.
A set that load() refuses isn't sealed; set.json stays as it was. Beyond that it judges nothing: whoever seals answers for the change, and a second
person reads the difference (README, "The second person")."""
import collections, json, os, re, sys
from pathlib import Path
import run, sentences

HERE = Path(__file__).resolve().parent
LINE = re.compile(r'(?m)^SEAL = "([^"]*)"')
TOOLS = ("run.py", "seal.py", "sentences.py", "cases.py")


def rows(folder, name):
    return [json.loads(line) for line in open(folder / name, encoding="utf-8")]


def bound(folder):
    """The digests of the page, the descriptor and the files of data: (edition, files)."""
    names = ("compiled.json", "expected.jsonl", *("records-%s.jsonl.gz" % rule for rule in run.RULES), "sentences.jsonl", *sorted("linux/" + p.name for p in (folder / "linux").iterdir()))
    return {n: run.sha((folder.parent / n).read_bytes()) for n in ("EDITION.md", "descriptor.json")}, {n: run.sha((folder / n).read_bytes()) for n in names}


def tools(folder):
    """The digests of the programs, that of run.py without its seal. They bind nothing; they show that one was changed."""
    return {n: run.sha(LINE.sub('SEAL = ""', (folder / n).read_bytes().decode()).encode()) for n in TOOLS if (folder / n).exists()}


def compare(old, new):
    """Names what two folders have differently: programs, documents, answers, sentences and their tests."""
    seal = run.sha((old / "set.json").read_bytes())
    if seal != LINE.search((old / "run.py").read_text(encoding="utf-8"))[1]:
        raise SystemExit("OLD isn't a sealed set: %s" % old)
    print("compared with the set sealed", seal)
    was, now = ({r["name"]: r for r in rows(f, "expected.jsonl")} for f in (old, new))
    def show(what, names):
        print("%s: %d %s" % (what, len(names), " ".join(sorted(names))))
    top, (edition, files) = json.loads((old / "set.json").read_text(encoding="utf-8")), bound(new)
    a, b = dict(top["edition"], **top["files"], **tools(old)), dict(edition, **files, **tools(new))
    show("files changed", [n for n in a.keys() | b.keys() if a.get(n) != b.get(n)])
    show("documents added", now.keys() - was.keys())
    show("documents removed", was.keys() - now.keys())
    both = [n for n in now if n in was]
    show("documents changed", [n for n in both if now[n]["document"] != was[n]["document"]])
    for rule in run.RULES:
        show("answers changed, " + rule, [n for n in both if now[n][rule] != was[n].get(rule)])
        kinds = {n: [" and ".join(sorted({e["ending"] for e in r[n].get(rule, {}).values()})) for r in (was, now)] for n in both}
        show("of these another ending, " + rule, ["%s (%s -> %s)" % (n, *k) for n, k in kinds.items() if k[0] != k[1]])
    was, now = ({(r["section"], r["words"]): r for r in rows(f, "sentences.jsonl")} for f in (old, new))
    for mark, one, other in (("- ", was, now), ("+ ", now, was)):
        for section, words in one:
            if (section, words) not in other:
                r = one[section, words]
                print("%s%s: %s\n      %s" % (mark, section, words, " ".join(r.get("tests", ())) or r.get("why")))
    drop = lambda r: {k: v for k, v in r.items() if k != "words"}
    for key in now:
        if key in was and drop(now[key]) != drop(was[key]):
            print("re-pointed %s: %s\n      %s -> %s" % (*key, *(" ".join(r.get("tests", ())) or r.get("why") for r in (was[key], now[key]))))


def main(argv):
    if len(argv) not in (1, 2) or not argv[0].strip() or argv == ["compare"]:
        raise SystemExit(__doc__)
    if argv[0] == "compare":
        return compare(Path(argv[1]).resolve(), HERE)
    expected = rows(HERE, "expected.jsonl")
    old = (HERE / "set.json").read_bytes() if (HERE / "set.json").exists() else b""
    before = json.loads(old or b"{}")
    try:
        edition, files = bound(HERE)
    except OSError as e:
        raise SystemExit("not sealed: %s is missing" % e.filename)
    for name in ("EDITION.md", "checks.json"):                 # both name the descriptor; compiled programs refuse every start when one doesn't
        if (HERE.parent / name).exists() and edition["descriptor.json"].encode() not in (HERE.parent / name).read_bytes():
            raise SystemExit("not sealed: %s doesn't name the digest of descriptor.json, %s" % (name, edition["descriptor.json"]))
    if sentences.main([str(HERE.parent / "EDITION.md")]):
        raise SystemExit("not sealed: sentences.jsonl doesn't fit the page")
    keys = collections.Counter((r["section"], r["words"]) for r in rows(HERE, "sentences.jsonl"))
    if max(keys.values()) > 1:
        raise SystemExit("not sealed: two rows for one sentence in sentences.jsonl: %s: %s" % keys.most_common(1)[0][0])
    text = (HERE / "run.py").read_bytes().decode()
    if len(LINE.findall(text)) != 1:
        raise SystemExit("not sealed: run.py has no line SEAL")
    named = LINE.search(text)[1]
    if len(argv) == 2:
        compare(Path(argv[1]).resolve(), HERE)
    top = dict(why=argv[0], before=named, edition=edition, documents=len(expected), endings={rule: dict(sorted(collections.Counter(e["ending"] for r in expected for e in r[rule].values()).items())) for rule in run.RULES},
               files=files, tools=tools(HERE))
    raw = (json.dumps(top, indent=1, ensure_ascii=False) + "\n").encode()
    new = LINE.sub('SEAL = "%s"' % run.sha(raw), text).encode()
    done = False
    try:
        write(HERE / "set.json", raw)
        run.load(HERE, run.sha(raw))
        write(HERE / "run.py", new)
        done = True
    except (run.Damaged, KeyError, TypeError, ValueError) as e:
        raise SystemExit("not sealed: %s" % (e if isinstance(e, run.Damaged) else "a row lacks something or has the wrong form: %r" % e))
    finally:
        if not done:                                           # also after an interruption; set.json and run.py must fit each other
            write(HERE / "set.json", old)
    if named != run.sha(old):
        print("CAREFUL: set.json wasn't the one that run.py named, so an earlier sealing was broken off or a file was edited; what is said below to have changed is counted from that file")
    differ = [n for part in ("edition", "files", "tools") if part in before for n in sorted(top[part].keys() | before.get(part, {}).keys()) if top[part].get(n) != before.get(part, {}).get(n)]
    for name in differ:
        print("changed:", name)
    if "EDITION.md" in differ and "sentences.jsonl" not in differ:
        print("CAREFUL: the page changed and no sentence did. Order, white space, a link, a heading, a head row or a sentence that stands twice: read its difference")
    print("documents", before.get("documents"), "->", top["documents"])
    for rule in run.RULES:
        was = before.get("endings", {}).get(rule, {})
        print("endings of %s: %s" % (rule, ", ".join("%s %s -> %s" % (k, was.get(k, 0), top["endings"][rule].get(k, 0)) for k in sorted(was.keys() | top["endings"][rule].keys()) if was.get(k) != top["endings"][rule].get(k)) or "the same counts"))
    if len(argv) == 1:
        print("no OLD was given, so documents, answers and sentences aren't named; see: seal.py compare OLD")
    print("before", named)
    print("sealed", run.sha(raw))
    print("SHA-256 of run.py, for the second person and the record of a freeze:", run.sha(new))


def write(path, raw):
    """All of the file or nothing."""
    part = path.with_name(path.name + ".part")
    part.write_bytes(raw)
    os.replace(part, path)


if __name__ == "__main__":
    main(sys.argv[1:])
