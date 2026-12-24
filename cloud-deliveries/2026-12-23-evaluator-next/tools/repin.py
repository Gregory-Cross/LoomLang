"""Makes the pins of a tree whose reference/ocaml/src was changed.   python3 -B repin.py OLD NEW
OLD is the tree before the change. NEW gets: the tables of places (program-sites.json, guard-sites.json), the digests in run.py, and the digest of run.py in
stream_reference.py. It can't make REFERENCE_IMAGES, the identities of the two Windows images.
A place keeps its number and moves with the text around it. Where its last letter is gone, it ends with the name that now stands at its start. Every place whose own text changed is printed, for a person to look at."""
import difflib, hashlib, importlib.util, itertools, json, re, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
SRC = "reference/ocaml/src/"


def runner(tree, n=itertools.count()):
    spec = importlib.util.spec_from_file_location("runner%d" % next(n), tree / "reference/ocaml/run.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def sha(b):
    return hashlib.sha256(b).hexdigest()


def mover(a, b):
    """offset in a -> offset in b: by equal lines, and inside changed lines by equal pieces"""
    x, y = a.splitlines(True), b.splitlines(True)
    p, q = ([0, *itertools.accumulate(map(len, rows))] for rows in (x, y))
    same = []
    for tag, i, j, k, l in difflib.SequenceMatcher(None, x, y, False).get_opcodes():
        if tag == "equal":
            same.append((p[i], p[j], q[k]))
        elif tag == "replace":
            for m in difflib.SequenceMatcher(None, a[p[i]:p[j]], b[q[k]:q[l]], False).get_matching_blocks():
                if m.size:
                    same.append((p[i] + m.a, p[i] + m.a + m.size, q[k] + m.b))

    def move(n, end=False):
        for s, e, t in same:
            if (s < n <= e) if end else (s <= n < e):
                return t + n - s
        return None
    return move


def moved(move, b, i, j):
    k, l = move(i), move(j, True)
    if k is None:
        raise SystemExit("the change removes the start of a place, old offset %d" % i)
    if l is None or l <= k:
        l = k + len(re.match(rb"[A-Za-z0-9_'.]*", b[k:])[0])
    return k, l


def main(old, new):
    R = runner(old); run = new / "reference/ocaml/run.py"; text = run.read_bytes().decode("utf-8")
    dump = lambda d: (json.dumps(d, indent=2, ensure_ascii=False) + "\n").encode()

    def swap(was, now, begin=0, end=None):
        nonlocal text
        part = text[begin:end]
        if part.count(was) != 1:
            raise SystemExit("run.py has %d times %s" % (part.count(was), was))
        text = text[:begin] + part.replace(was, now) + ("" if end is None else text[end:])
    pin = lambda b: "(%d, '%s')" % (len(b), sha(b))
    kept = lambda name, b: json.loads(b) if dump(json.loads(b)) == b else sys.exit(name + " is laid out in another way")
    # Where the evaluator reads the document.
    raw = (old / SRC / "program-sites.json").read_bytes(); table = kept("program-sites.json", raw); before = json.loads(raw)
    a, b = ((t / SRC / "program.ml").read_bytes() for t in (old, new))
    move = mover(a, b); table["source_sha256"] = sha(b)
    for s in table["sites"]:
        i, j = s["start"], s["end"]; s["start"], s["end"] = moved(move, b, i, j)
        if a[i:j] != b[s["start"]:s["end"]]:
            print("place %d, now line %d:\n    %s\n -> %s" % (s["id"], b[:s["start"]].count(b"\n") + 1, *(" ".join(t.decode().split())[:400] for t in (a[i:j], b[s["start"]:s["end"]]))))
    (new / SRC / "program-sites.json").write_bytes(dump(table)); swap(pin(raw), pin(dump(table)))
    # Where it compares. These offsets are those of the text with the first table's places put in.
    raw = (old / SRC / "guard-sites.json").read_bytes(); guards = kept("guard-sites.json", raw)
    for name, g in guards["modules"].items():
        a, b = ((t / SRC / name).read_bytes() for t in (old, new))
        if name == "program.ml":
            a, b = R.instrument_sites(a, before, "program"), R.instrument_sites(b, table, "program")
        elif a != b:
            raise SystemExit("%s has compared places too, and this tool doesn't move them" % name)
        else:
            continue
        if g["source_sha256"] != sha(a):
            raise SystemExit("guard-sites.json isn't that of " + name)
        move = mover(a, b); g["source_sha256"] = sha(b)
        for row in g["sites"]:
            i, j, k, l = row["range"]; row["range"] = [*moved(move, b, i, l), 0, 0]; row["range"] = [row["range"][0], *moved(move, b, j, k), row["range"][1]]
            if a[i:l] != b[row["range"][0]:row["range"][3]]:
                print("compared place", row["site"], "changed")
    (new / SRC / "guard-sites.json").write_bytes(dump(guards)); swap(pin(raw), pin(dump(guards)))
    for path, item in R.lock_entries(R.SOURCE_LOCK, 17).items():
        data = (new / SRC / path).read_bytes()
        swap("%s %d %s" % (item["sha256"], item["bytes"], path), "%s %d %s" % (sha(data), len(data), path))
    run.write_bytes(text.encode()); N = runner(new)
    for probe, name in ((False, "REGULAR_SOURCES"), (True, "PROBE_SOURCES")):
        with tempfile.TemporaryDirectory() as folder:
            N.stage_sources(Path(folder), probe, N.lock_entries(N.SOURCE_LOCK + N.SWITCH_LOCKS["probe" if probe else "regular"], 18))
            for file, was in getattr(R, name).items():
                begin = text.index(name + " = {"); data = (Path(folder) / file).read_bytes()
                swap("'%s': (%d, '%s')" % (file, *was), "'%s': %s" % (file, pin(data)), begin, text.index("}", begin))
    run.write_bytes(text.encode())
    path = new / "compiler/m2/development/stream_reference.py"; data = path.read_bytes().decode()
    was = sha((old / "reference/ocaml/run.py").read_bytes())
    if data.count(was) != 1:
        raise SystemExit("stream_reference.py doesn't name the old run.py")
    path.write_bytes(data.replace(was, sha(text.encode())).encode())
    print("run.py", sha(text.encode()))


if __name__ == "__main__":
    main(*(Path(p).resolve() for p in sys.argv[1:3]))
