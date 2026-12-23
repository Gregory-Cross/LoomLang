#!/usr/bin/env python3
"""changes.py BUILT_FOLDER SCRATCH   Change one definition or one program in a copy and build again.

BUILT_FOLDER is a copy of reference/lean/E3 with the folder Proved beside LoomE3, already built (a second lean_lib `Proved`
with globs = ["Proved.+"]). Lake and Lean must be on PATH. For each change: which modules break, and the first errors with
their line and the theorem they stand in. A change marked quiet is expected to break nothing."""
import re, shutil, subprocess, sys
from pathlib import Path

base, scratch = map(Path, sys.argv[1:3])
P, T, PR, R = "Proved/Parity.lean", "Proved/TupleSum.lean", "LoomE3/Price.lean", "LoomE3/Run.lean"
CHANGES = [
    ("price: a sum costs 3p instead of 4p", PR, "work := a + b + (m + 1) + 4 * pw a b", "work := a + b + (m + 1) + 3 * pw a b"),
    ("price: a difference constructs one digit more", PR, "cons := bits (x - y)", "cons := bits (x - y) + 1"),
    ("price: the entry costs 2", PR, ".known .topEntry 1 0", ".known .topEntry 2 0"),
    ("price: bits(0) = 0", "LoomE3/Value.lean", "if n = 0 then 1 else", "if n = 0 then 0 else"),
    ("run: a case outside the choice goes to else", R, "  | _ => some (.ret .none)", "  | _ => match els with | some e => some (.eval env e) | none => some (.ret .none)"),
    ("run: less and greater are exchanged", PR, "if x < y then 0 else if x = y then 1 else 2", "if x < y then 2 else if x = y then 1 else 0"),
    ("run: an event needs more than its work left", R, "else if b.W < q.work then", "else if b.W ≤ q.work then"),
    ("program 1: the base case for 1 is 0", P, '(1,.lit (at_ "oneBase") (.nat 1))]\n    (some', '(1,.lit (at_ "oneBase") (.nat 0))]\n    (some'),
    ("program 1: compare(1, n)", P, '(.prim (at_ "cmp") .compare (.loc (at_ "n1") 0) (.lit (at_ "one") (.nat 1)))\n    order', '(.prim (at_ "cmp") .compare (.lit (at_ "one") (.nat 1)) (.loc (at_ "n1") 0))\n    order'),
    ("program 2: t[i] + s instead of s + t[i]", T, '.prim (at_ "add") .add (.loc (at_ "s1") 3) (.get (at_ "field") (.loc (at_ "t2") 1) (.loc (at_ "i3") 2))]', '.prim (at_ "add") .add (.get (at_ "field") (.loc (at_ "t2") 1) (.loc (at_ "i3") 2)) (.loc (at_ "s1") 3)]'),
    ("program 2: the sum starts with 1", T, '.lit ⟨"sum", "s0"⟩ (.nat 0)', '.lit ⟨"sum", "s0"⟩ (.nat 1)'),
    ("quiet? a site has another name", P, '(.loc (at_ "n2") 0) (.lit (at_ "two") (.nat 2))', '(.loc (at_ "n9") 0) (.lit (at_ "two") (.nat 2))'),
    ("quiet? a definition has another name", P, '⟨"parity",1,.plain body⟩', '⟨"remainder",1,.plain body⟩'),
    ("quiet? two different sites get one name", T, '(.loc (at_ "i3") 2)', '(.loc (at_ "i2") 2)'),
    ("quiet? visits are counted from 2", R, "t.countP (fun e => decide (e.site = s)) + 1", "t.countP (fun e => decide (e.site = s)) + 2"),
    ("quiet? a refusal reports one unit too much work", R, ".work, q.work, q.lo, q.hi, b, q.operands⟩, b, t⟩", ".work, q.work + 1, q.lo, q.hi, b, q.operands⟩, b, t⟩"),
    ("quiet? if both kinds are short, construction is named", R, "  else if b.W < q.work then", "  else if b.W < q.work ∧ b.C < q.cons then\n    .stop ⟨.cut ⟨s, v, q.row.ifRefused, .construction, q.work, q.lo, q.hi, b, q.operands⟩, b, t⟩\n  else if b.W < q.work then"),
]


def where(text, line):
    """Name of the declaration around a line."""
    for l in reversed(text.split("\n")[:line]):
        m = re.match(r"\s*(?:@\[.*\] )?(?:theorem|def|example|instance)\s*(\S*)", l)
        if m:
            return m[1] or "example"
    return "?"


for n, (title, file, old, new) in enumerate([("control: nothing changed", P, "", "")] + CHANGES):
    place = scratch / f"change{n}"
    shutil.copytree(base, place)
    path = place / file
    text = path.read_text()
    if old:
        assert text.count(old) == 1, (title, text.count(old))
        path.write_text(text.replace(old, new))
    print(f"\n{title}   [{file}]")
    for target in ("Proved", "LoomE3"):
        r = subprocess.run(["lake", "build", target], cwd=place, capture_output=True, text=True)
        out = r.stdout + r.stderr
        errors = re.findall(r"error: (\S+\.lean):(\d+):\d+: ([^\n]*)", out)
        failed = re.findall(r"^- (\S+)", out, re.M)
        print(f"  {target}: " + ("builds" if r.returncode == 0 else "BREAKS in " + ", ".join(failed)))
        shown = []
        for f, l, said in errors:
            name = f"{f}:{l} {where((place / f).read_text(), int(l))}"
            if name.split()[1] + ":" not in [s.split()[1] for s in shown]:
                shown.append(name + ": " + said[:70])
        for s in shown[:6]:
            print("     ", s)
        if len(shown) > 6:
            print(f"      and in {len(shown) - 6} further declarations")
    shutil.rmtree(place)
