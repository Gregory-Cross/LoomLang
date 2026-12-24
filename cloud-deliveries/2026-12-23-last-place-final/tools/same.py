"""same.py OLD NEW: does edition 3 (and do 1 and 2) stay as built? Every start of the shelf, of edition 3's test set and of the repository's tables with a
profile other than a4-pair: C text of the program and manifest in both modes, on both trees. For the shelf and the test set also whole images, linked by
WINGCC from both trees and compared byte for byte (one for each program text). And each unit of the runtime, compiled with both machines' GCC at -O0 and -O2."""
import collections, concurrent.futures as cf, glob, hashlib, json, os, runpy, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
sha = lambda b: hashlib.sha256(b).hexdigest()
FLAGS = ["-std=c11", "-fno-inline", "-fno-lto", "-Wall", "-Wextra", "-Werror"]


def starts(tree):
    tree, out = Path(tree), []
    shelf = runpy.run_path(str(tree / "examples/run.py"), run_name="shelf")
    for row in json.loads((tree / "examples/catalogue.json").read_text()):
        at = tree / "examples" / row["name"]
        for p in sorted(at.glob("input-*.json")):
            out.append(("shelf", row["name"] + " " + p.name, shelf["make_start"](json.loads((at / "program.json").read_text()), row["kind"], json.loads(p.read_text()))[1]))
    for p in sorted((tree / "compiler/m2/editions/E3/tests/documents").rglob("*")):
        if p.is_file():
            out.append(("set", p.name, p.read_bytes()))
    met = set()
    def look(x, n, name):
        if type(x) is dict:
            if {"program", "context", "pool", "grant"} <= x.keys():
                d = x["context"].get("descriptors") if type(x["context"]) is dict else None
                key = json.dumps([x["program"], x["pool"], x.get("declarations"), d], sort_keys=True)
                if type(d) is dict and d.get("profile") != "a4-pair" and key not in met:
                    met.add(key); out.append(("tables", name, json.dumps(x, separators=(",", ":"), ensure_ascii=False).encode()))
                return
            x = list(x.values())
        if type(x) is list and n < 7:
            for y in x:
                look(y, n + 1, name)
    for p in sorted((tree / "compiler").rglob("*.json*")):
        if p.suffix in (".json", ".jsonl"):
            try:
                rows = [json.loads(p.read_text())] if p.suffix == ".json" else [json.loads(x) for x in p.read_text().splitlines()]
            except (ValueError, UnicodeDecodeError, RecursionError):
                continue
            look(rows, 0, p.name)
    return out


def worker(tree):
    """Each line: kind, bytes. Answers with the digests, and with the digest of the linked image for the shelf and the set."""
    sys.path[:0] = [tree + "/compiler/m2/machine"]
    import a1_bundle
    made, objects = {}, Path(tempfile.mkdtemp(dir=os.environ["WORK"]))
    def built(units, name, level="-O0"):
        key = sha(b"".join(units[n] for n in sorted(units) if n.endswith(".h") or n == name) + level.encode())
        at = objects / (key + ".o")
        if not at.exists():
            with tempfile.TemporaryDirectory(dir=objects) as t:
                for n, b in units.items():
                    Path(t, n).write_bytes(b)
                subprocess.run([os.environ["WINGCC"], *FLAGS, level, "-c", name, "-o", "u.o"], cwd=t, check=True, capture_output=True)
                at.write_bytes(Path(t, "u.o").read_bytes())
        return at
    for line in sys.stdin:
        kind, raw = json.loads(line); raw = raw.encode("latin-1")
        try:
            row = []
            for mode in ("production", "development"):
                units, meta = a1_bundle.bundle(raw, mode, None, 160 if mode == "development" else 0)
                row += [sha(units["program.c"]), {k: sha(json.dumps(v, sort_keys=True, default=str).encode()) for k, v in meta.items()}]
                frames = {f: 304 for f in a1_bundle.generated(raw)}
                row.append(sha(json.dumps([a1_bundle.finish(raw, mode, None, frames, 304 if mode == "development" else 0)[1].get(k) for k in ("B", "calls", "frames", "jumps", "stack", "hands")]).encode()))
                if kind != "tables" and mode == "production":
                    if row[0] not in made:
                        parts = [str(built(units, n)) for n in sorted(units) if n.endswith(".c")]
                        exe = objects / "a.exe"
                        subprocess.run([os.environ["WINGCC"], "-static", "-Wl,--no-insert-timestamp", *parts, "-o", str(exe)], check=True, capture_output=True, cwd=objects)
                        made[row[0]] = sha(exe.read_bytes())
                    row.append(["image", made[row[0]]])
            print(json.dumps(row), flush=True)
        except subprocess.CalledProcessError as e:
            print(json.dumps("BUILD " + e.stderr.decode()[-200:]), flush=True)
        except (Exception, SystemExit) as e:
            print(json.dumps("refused: " + str(e)[:120]), flush=True)


def answers(tree, rows, jobs):
    def part(k):
        text = "".join(json.dumps([a, c.decode("latin-1")]) + "\n" for a, _, c in rows[k::jobs])
        p = subprocess.run([sys.executable, "-B", __file__, "--worker", tree], input=text, capture_output=True, text=True)
        assert p.returncode == 0, p.stderr[-500:]
        return [json.loads(x) for x in p.stdout.splitlines()]
    out = [None] * len(rows)
    with cf.ThreadPoolExecutor(jobs) as pool:
        for k, got in enumerate(pool.map(part, range(jobs))):
            out[k::jobs] = got
    return out


def runtime(tree, rows):
    """The machine code of each unit but program.c, for one start of each profile."""
    out = {}
    code = "import sys,json; sys.path[:0]=[sys.argv[1]+'/compiler/m2/machine']; import a1_bundle; from pathlib import Path\nfor m in ('production','development'):\n u,_=a1_bundle.bundle(sys.stdin.buffer.read() if m=='production' else raw,m,None,0 if m=='production' else 160)\n raw=raw if m!='production' else None\n"
    code = "import sys; sys.path[:0]=[sys.argv[1]+'/compiler/m2/machine']; import a1_bundle; from pathlib import Path\nraw=sys.stdin.buffer.read()\nu,_=a1_bundle.bundle(raw,sys.argv[3],None,160 if sys.argv[3]=='development' else 0)\nfor n,b in u.items(): Path(sys.argv[2],n).write_bytes(b)"
    for profile, raw in rows.items():
        for mode in ("production", "development"):
            for gcc, more in (("gcc", ["-isystem", tree + "/compiler/m2/editions/E3/tests/linux"]), (os.environ["WINGCC"], [])):
                for level in ("-O0", "-O2"):
                    with tempfile.TemporaryDirectory(dir=os.environ["WORK"]) as t:
                        subprocess.run([sys.executable, "-B", "-c", code, tree, t, mode], input=raw, check=True)
                        for c in sorted(x for x in os.listdir(t) if x.endswith(".c")):
                            p = subprocess.run([gcc, *FLAGS[:-3], level, *more, "-c", c, "-o", "u.o"], cwd=t, capture_output=True)
                            out[profile, mode, Path(gcc).name, level, c] = sha(Path(t, "u.o").read_bytes()) if p.returncode == 0 else "no: " + p.stderr.decode()[:80]
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--worker":
        worker(sys.argv[2]); sys.exit()
    old, new = sys.argv[1:3]
    rows = starts(old)
    part = sys.argv[3:]
    with cf.ThreadPoolExecutor(2) as pool:
        a, b = pool.map(lambda t: answers(t, rows, 2), (old, new))
    count, other, manifest = collections.Counter(), [], collections.Counter()
    for (kind, name, _), x, y in zip(rows, a, b):
        count[kind + " starts"] += 1
        if type(x) is str or type(y) is str:
            count[kind + (" refused alike" if x == y else " REFUSED OTHERWISE")] += 1
            if x != y or x.startswith("BUILD"):
                other.append([kind, name, x if type(x) is str else "built", y if type(y) is str else "built"])
            continue
        texts = x[0] == y[0] and [v for v in x if type(v) is str] == [v for v in y if type(v) is str]
        count[kind + (" same text, frames, bound" if texts else " OTHER TEXT")] += 1
        for p, q in zip(x, y):
            if type(p) is dict:
                manifest.update("differs: " + k if p.get(k) != q.get(k) else "same: " + k for k in p.keys() | q.keys())
            if type(p) is list:
                count[kind + (" same image" if p == q else " OTHER IMAGE")] += 1
    first = {}
    for (kind, name, raw), x in zip(rows, a):
        if type(x) is not str:
            first.setdefault(json.loads(raw)["context"]["descriptors"]["profile"], raw)
    m, n = runtime(old, first), runtime(new, first)
    print(json.dumps(dict(counts=dict(sorted(count.items())), different_images_among_them=len({v[1] for x in a if type(x) is list for v in x if type(v) is list}), manifest_members=dict(sorted(manifest.items())),
          other=other[:10], runtime=dict(profiles=sorted(first), compared=len(m), same=sum(m[k] == n[k] and not m[k].startswith("no") for k in m), not_compiled=sorted({k[2] + " " + v for k, v in m.items() if v.startswith("no")})[:4], other=[" ".join(k) for k in m if m[k] != n[k]][:10])), indent=1))
