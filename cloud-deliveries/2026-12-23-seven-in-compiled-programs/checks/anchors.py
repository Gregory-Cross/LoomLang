"""Do the repository's tests still find the lines in which they plant faults?   python3 -B anchors.py OLD NEW
Every text of a Python file under compiler/ that stands in a file of the runtime or the writer must stand there as often as before."""
import ast, pathlib, sys
old, new = (pathlib.Path(x) / "compiler/m2" for x in sys.argv[1:3])
files = [p.relative_to(old) for d in ("runtime", "machine", "integration") for p in sorted((old / d).glob("*")) if p.suffix in (".c", ".h", ".py")]
a, b = ({f: (root / f).read_bytes().decode().replace("\r\n", "\n") for f in files} for root in (old, new))
texts = set()
for p in old.rglob("*.py"):
    for n in ast.walk(ast.parse(p.read_bytes())):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value) > 12:
            texts.add((n.value, p.name))
met = bad = 0
for text, where in sorted(texts):
    for f in files:
        if a[f].count(text) and f.name != where:
            met += 1
            if a[f].count(text) != b[f].count(text):
                bad += 1
                print(f"{where}: {f} had {a[f].count(text)}, has {b[f].count(text)}: {text[:150]!r}")
print(met, "places of a text,", bad, "changed")
