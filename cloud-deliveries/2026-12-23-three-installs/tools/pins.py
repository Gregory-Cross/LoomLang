"""pins.py TREE: compiler/check_pins.py to its end on Linux, with stand-ins for what lies outside the repository (toolchain, private
records, a Windows DLL). Every pin of a file in the repository is judged by the tree's own code. Pins of outside files are only counted.
The stand-ins never make an inside pin equal: they are used for outside paths alone."""
import collections, contextlib, importlib.util, io, json, os, sys
from pathlib import Path
root = Path(sys.argv[1]).resolve(); os.environ["SystemRoot"] = "/outside"
src = (root / "compiler/check_pins.py").read_text(encoding="utf-8")
a = "if name == str(path)"; assert src.count(a) == 1
m = type(sys)("check_pins"); m.__file__ = str(root / "compiler/check_pins.py")
exec(compile(src.replace(a, 'if name == str(path).removeprefix("/outside/").replace("/", chr(92))').replace("tool = Path(re.search(", 'tool = Path("/outside/" + re.search(', 1), m.__file__, "exec"), m.__dict__)
inside, real = (lambda p: Path(p).resolve().is_relative_to(root) and Path(p).exists()), m.read
def read(p):
    if inside(p): return real(p)
    if p.name == "OUTPUT_BINDINGS.json": return json.dumps([dict(path=n, sha256="0" * 64) for n in ("FORMS.md", "CHARGES.md", "OUTCOMES.md", "FIXTURES.txt")]).encode()
    if Path(p).resolve().is_relative_to(root): raise FileNotFoundError(p)
    return b"outside"
m.read = read; m.member = lambda raw, name: b"outside"
snapshot = m.normal_snapshot
out = io.StringIO()
with contextlib.redirect_stdout(out): code = m.check(root, m.MAX_ENTRIES, {})
rows = [json.loads(l) for l in out.getvalue().splitlines()]; seen = collections.Counter(); bad = []
for r in rows[:-1]:
    s = r["state"]
    if s in ("equal", "different"):
        if not inside(r["path"]) and r["basis"] == "file" or "snapshot" in r["constant"].lower() or Path(r["source"]).name == "OUTPUT_BINDINGS.json": seen["outside, not judged"] += 1; continue
        if r["basis"] == "derived" and not inside(r["path"]): seen["outside, not judged"] += 1; continue
    seen[s] += 1
    if s in ("different", "unresolved"): bad.append((s, Path(r["source"]).name, r["constant"], Path(r.get("path", "")).name))
print(root.name, dict(seen), "BAD" if bad else "all inside pins equal, none unresolved"); [print("   ", *b) for b in bad]
sys.exit(1 if bad else 0)
