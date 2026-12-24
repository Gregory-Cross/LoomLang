"""python3 guard.py CLONE [plants-only]: two theorems of one name in two files. The fault and its cure."""
import re, subprocess, sys
from pathlib import Path
W = Path(sys.argv[1]); F = Path(__file__).parent
t = (F/"r5-mends.patch").read_text(encoding="utf-8")
keep = [p for p in re.split(r"(?=^diff --git )", t, flags=re.M) if p and any(x in p.split("\n")[0] for x in ("E3/checks/each_other.py", "/checks/faults.py"))]
assert len(keep) == 3
subprocess.run(["git", "apply", "--index", "-"], cwd=W, input="".join(keep).encode(), check=True)
def edit(path, *pairs):
    f = W/path; s = f.read_text(encoding="utf-8")
    for a, b in pairs: assert s.count(a) == 1, a; s = s.replace(a, b)
    f.write_text(s, encoding="utf-8")
if len(sys.argv) < 3:
    A = "  for m in env.header.moduleNames, d in env.header.moduleData do\n    unless [`Init"
    B = '        if i matches .axiomInfo _ then throw (IO.userError s!"the file {m} has the axiom {i.name}")\n'
    edit("reference/lean/E3/checks/Fingerprint.lean",
      (A, '''  -- And what each proof itself names: of two theorems of one name in two files `env` holds only one. So look in each file, for the axioms of any file.
  let mut axioms : Std.HashSet Name := {}
  for d in env.header.moduleData do
    for i in d.constants do
      if i matches .axiomInfo _ && ![``propext, ``Classical.choice, ``Quot.sound].contains i.name then axioms := axioms.insert i.name
''' + A),
      (B, B + '''        for c in i.getUsedConstantsAsSet.toList do
          if axioms.contains c then throw (IO.userError s!"the file {m}: {i.name} rests on the axiom {c}")
'''))
    edit("reference/lean/E3/README.md", ("It reads the finished files as data and runs nothing of them.", "It reads the finished files as data and runs nothing of them. Nobody looks at `Main.lean` in this way: it has the program `e3run` and no theorem."))
