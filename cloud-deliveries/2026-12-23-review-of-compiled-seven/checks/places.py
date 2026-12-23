"""Texts that a test of the repository looks for in the compiler's or the runtime's sources: is each found as often as before?   python3 -B places.py OLD NEW
Every string of 12 characters or more in a .py under compiler/m2/development and compiler/m2/integration that occurs in a source file of OLD."""
import ast, sys
from pathlib import Path
old, new = map(Path, sys.argv[1:3])
files = [p.relative_to(old) for d in ("runtime", "machine", "integration") for p in sorted((old / "compiler/m2" / d).glob("*")) if p.suffix in (".c", ".h", ".py") and not p.name.endswith("_test.py")]
text = {t: {f: (t / f).read_text(encoding="utf-8") for f in files} for t in (old, new)}
n = bad = 0
for p in sorted([*(new / "compiler/m2/development").glob("*.py"), *(new / "compiler/m2/integration").glob("*.py"), *(new / "compiler/m2/machine").glob("*.py")]):
    for s in {x.value for x in ast.walk(ast.parse(p.read_text(encoding="utf-8"))) if isinstance(x, ast.Constant) and isinstance(x.value, str) and len(x.value) >= 12}:
        for f in files:
            if f.name == p.name: continue
            a, b = text[old][f].count(s), text[new][f].count(s)
            if a:
                n += 1
                if a != b: bad += 1; print(f"{p.name}: {f.name} had {a}, has {b}: {s[:100]!r}")
print(n, "places,", bad, "changed")
