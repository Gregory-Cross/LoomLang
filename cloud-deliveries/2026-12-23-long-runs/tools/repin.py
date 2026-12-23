"""repin.py OLD NEW: gives the checkout NEW, whose reference/ocaml/src was changed, the pins and the site tables that its staging asks for.
OLD is the unchanged checkout. Offsets of sites move with the text around them; a site whose own ends were changed stops the tool. What it
can't make is the identity of the two Windows images (REFERENCE_IMAGES in run.py) and, after them, the digest of run.py in stream_reference.py."""
import difflib, hashlib, importlib.util, json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True


def runner(repo):
    spec = importlib.util.spec_from_file_location("r" + str(abs(hash(str(repo)))), repo / "reference/ocaml/run.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def sha(b):
    return hashlib.sha256(b).hexdigest()


def mover(a, b):
    """The place in b of an offset in a. Whole lines first, then letters within the changed lines."""
    x, y = a.splitlines(True), b.splitlines(True)
    at = lambda rows: [0, *__import__("itertools").accumulate(map(len, rows))]
    p, q = at(x), at(y)
    spans = []
    for tag, i, j, k, l in difflib.SequenceMatcher(None, x, y, False).get_opcodes():
        if tag == "equal":
            spans.append((p[i], p[j], q[k]))
        elif tag == "replace":
            u, v = b"".join(x[i:j]).decode("latin1"), b"".join(y[k:l]).decode("latin1")
            for m in difflib.SequenceMatcher(None, u, v, False).get_matching_blocks():
                if m.size > 3:
                    spans.append((p[i] + m.a, p[i] + m.a + m.size, q[k] + m.b))

    def move(n, end=False):
        for s, e, t in spans:
            if (s < n <= e) if end else (s <= n < e):
                return t + n - s
        raise SystemExit("the change touches the end of a site at offset %d: %r" % (n, a[max(0, n - 60):n + 60]))
    return move


old, new = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
src = "reference/ocaml/src/"
R = runner(old)
text = (new / "reference/ocaml/run.py").read_text(encoding="utf-8")
before = (old / src / "program.ml").read_bytes(); after = (new / src / "program.ml").read_bytes()
table = json.loads((old / src / "program-sites.json").read_bytes())
dump = lambda d: (json.dumps(d, indent=2, ensure_ascii=False) + "\n").encode()
assert dump(table) == (old / src / "program-sites.json").read_bytes().replace(b"\r\n", b"\n") or print("note: the table's own format differs")
move = mover(before, after)
done = json.loads(json.dumps(table)); done["source_sha256"] = sha(after)
for s in done["sites"]:
    s["start"], s["end"] = move(s["start"]), move(s["end"], True)
raw = dump(done); (new / src / "program-sites.json").write_bytes(raw)
swap = lambda was, now: None
pairs = [("SITE program", R.SITE_TABLES["program"], (len(raw), sha(raw)))]
guards = json.loads((old / src / "guard-sites.json").read_bytes())
g = guards["modules"]["program.ml"]
u, v = R.instrument_sites(before, table, "program"), R.instrument_sites(after, done, "program")
assert sha(u) == g["source_sha256"]
move = mover(u, v)
for row in g["sites"]:
    a, b, c, d = row["range"]
    row["range"] = [move(a), move(b), move(c, True), move(d, True)]
g["source_sha256"] = sha(v)
raw = dump(guards); (new / src / "guard-sites.json").write_bytes(raw)
pairs.append(("GUARD", R.GUARD_SITES, (len(raw), sha(raw))))
for size, digest in [p[1] for p in pairs]:
    now = next(p[2] for p in pairs if p[1] == (size, digest))
    assert text.count("(%d, '%s')" % (size, digest)) == 1
    text = text.replace("(%d, '%s')" % (size, digest), "(%d, '%s')" % now)
for path, item in R.lock_entries(R.SOURCE_LOCK, 17).items():
    data = (new / src / path).read_bytes()
    line = "%s %d %s" % (item["sha256"], item["bytes"], path)
    assert text.count(line) == 1
    text = text.replace(line, "%s %d %s" % (sha(data), len(data), path))
target = new / "reference/ocaml/run.py"
target.write_text(text, encoding="utf-8", newline="\n")
# The staged texts, now that staging works.
N = runner(new)
import tempfile
for probe, name in ((False, "REGULAR_SOURCES"), (True, "PROBE_SOURCES")):
    with tempfile.TemporaryDirectory() as t:
        N.stage_sources(Path(t), probe, N.lock_entries(N.SOURCE_LOCK + N.SWITCH_LOCKS["probe" if probe else "regular"], 18))
        for file, (size, digest) in getattr(R, name).items():
            data = (Path(t) / file).read_bytes()
            a, b = text.index(name + " = {"), None
            b = text.index("}", a)
            part = text[a:b]
            line = "'%s': (%d, '%s')" % (file, size, digest)
            assert part.count(line) == 1, (name, file)
            text = text[:a] + part.replace(line, "'%s': (%d, '%s')" % (file, len(data), sha(data))) + text[b:]
target.write_text(text, encoding="utf-8", newline="\n")
print("sites", len(done["sites"]), "guards", len(g["sites"]))
