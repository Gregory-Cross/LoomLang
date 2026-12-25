#!/usr/bin/env python3
"""pins_linux.py TREE    Runs the accounting of TREE/compiler/check_pins.py where it can't finish: on Linux, without the files of the Windows PC.
Files outside the tree that aren't here get a stand-in, so each comparison with one of them says "different"; those are counted apart and settle
nothing. What is settled: every 64-digit digest in every code file of the tree, whether check_pins.py knows it, and whether each digest of a file
INSIDE the tree is right. Exit 0 if no digest is unknown and none of a file inside is wrong. It doesn't replace check_pins.py on the PC."""
import contextlib, io, json, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
tree = Path(sys.argv[1]).resolve(); source = (tree / "compiler/check_pins.py").read_text(encoding="utf-8")
for a, b in (("if name == str(path):", "if name.replace(chr(92), '/') == str(path).replace(chr(92), '/'):"),
             ("resolve().is_relative_to(base):", "resolve().is_relative_to(base.resolve()):")):       # C:\\... is no whole path on Linux
    assert source.count(a) == 1, a; source = source.replace(a, b)
m = {"__name__": "check_pins", "__file__": str(tree / "compiler/check_pins.py")}
exec(compile(source, m["__file__"], "exec"), m)
real, member = m["read"], m["member"]; faked = set()
def read(path):
    try: return real(path)
    except FileNotFoundError:
        if Path(path).resolve().is_relative_to(tree): raise
        faked.add(str(path))
        return json.dumps([{"path": n, "sha256": "0" * 64} for n in ("FORMS.md", "CHARGES.md", "OUTCOMES.md", "FIXTURES.txt")]).encode() if path.name == "OUTPUT_BINDINGS.json" else b"stand-in"
m["read"] = read; m["member"] = lambda data, name: b"stand-in" if data == b"stand-in" else member(data, name)
os.environ.setdefault("SystemRoot", "C:/Windows"); out = io.StringIO()
with contextlib.redirect_stdout(out): m["check"](tree, m["MAX_ENTRIES"], {})
rows = [json.loads(l) for l in out.getvalue().splitlines()]
unknown = [r for r in rows if r.get("state") == "unresolved"]
wrong = [r for r in rows if r.get("state") == "different" and r["path"] not in faked and r["constant"] not in ("BASE_SNAPSHOT", "normal snapshot")]
for r in unknown: print("UNKNOWN  ", r["source"], r["expected"])
for r in wrong: print("DIFFERENT", r["source"], r["constant"], "for", r["path"])
end = rows[-1]; print(f"{end['entries']} entries, {end['code_literals']} digests in code, {end['counts']}; {len(unknown)} unknown, {len(wrong)} wrong for a file in the tree; {len(faked)} files outside had a stand-in")
sys.exit(bool(unknown or wrong))
