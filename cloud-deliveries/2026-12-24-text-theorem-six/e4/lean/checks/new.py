"""python3 -B checks/new.py [WORDS]   changes in Begins.lean, Digest.lean, Answers.lean and in the C text, each in the tree and taken back: does the file that is due stop?
Builds only that file. Works in place (one after another), so don't run it beside a build."""
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
B, D, A, X = "Text/Begins.lean", "Text/Digest.lean", "Text/Answers.lean", "texts/shelf.c.txt"
FAULTS = [
    ("grounds: a missing allowance is none", B, "(if s.rest.work.isNone || s.rest.construction.isNone then 1 else 0)", "(if s.rest.work.isNone && s.rest.construction.isNone then 1 else 0)", A),
    ("grounds: an unknown place is none", B, "(if s.rest.linked && !t.selects f x then 1 else 0)", "(if s.rest.linked && t.selects f x then 1 else 0)", A),
    ("grounds: a handle that isn't admitted is none", B, "(if s.label.isNone then 1 else 0)", "(if s.label.isNone then 0 else 0)", A),
    ("grounds: a value's cases aren't looked at", B, "(((s.label.map inside).getD 0) +", "(((s.label.map fun _ => 0).getD 0) +", B),
    ("grounds: a number above the count passes", B, "(if j < c.count then 0 else 1) + faults ch v", "(if j < c.count then 0 else 0) + faults ch v", B),
    ("document: labels of literals may be missing", B, "(t.labels ++ s.rest.reserved ++", "(s.rest.reserved ++", B),
    ("document: a plan may name a `let`", B, "!r.op.structural && r.definition = i", "r.definition = i", B),
    ("supposition: a run may begin with a ground", B, "t.orderly s = true ∧ t.grounds s = 0 ∧ ∃ o", "t.orderly s = true ∧ ∃ o", B),
    ("supposition: a report says nothing of a ground", B, "C.last text s = some .report → t.grounds s = 1", "C.last text s = some .report → t.grounds s = t.grounds s", B),
    ("supposition: the last line isn't named", B, "    C.last text s = some .report ∨ C.last text s = some .projection\n  /-- `else", "    C.last text s = some .report ∨ C.last text s ≠ some .report\n  /-- `else", B),
    ("supposition: a report never comes, which contradicts nothing said here but the machine", B, "→ t.grounds s = 1\n", "→ False\n", B),
    ("statement: the record for a start that is reported", B, "C.last text s = some .report ∨ C.last text s = some .projection ∧\n      ∃ o, s.offer", "C.last text s = some .projection ∧\n      ∃ o, s.offer", B),
    ("digest: one constant of SHA-256", D, "0x428a2f98", "0x428a2f99", A),
    ("digest: the length of the message is left out", D, "(8 * n) >>> (8 * i) % 256", "0 * (8 * n) >>> (8 * i) % 256", A),
    ("record: the values of literals are left out", D, "listed ((w.pool.filter fun x => labels.contains x.1).map", "listed ((w.pool.filter fun x => labels.contains x.1 && false).map", A),
    ("record: the places of a prim's operands exchanged", D, "| .prim o a b => some (listed [text' o, number (d.at a), number (d.at b)])", "| .prim o a b => some (listed [text' o, number (d.at b), number (d.at a)])", A),
    ("carries: any digest passes", D, "| some t, some h => t.subject = h\n", "| some t, some h => t.subject = h || h = h\n", D),
    ("belongs: the digest isn't asked for", D, "| some p => accepts text p && carries text w\n", "| some p => accepts text p\n", D),
    ("text: another digest", X, '"6cd01a85', '"6cd01a86', A),
]
word = sys.argv[1] if len(sys.argv) > 1 else ""; good = 0; rows = [f for f in FAULTS if word in f[0]]
for what, file, old, new, due in rows:
    path = HERE / file; whole = path.read_bytes(); assert whole.count(old.encode()) == 1, (what, whole.count(old.encode()))
    try:
        path.write_bytes(whole.replace(old.encode(), new.encode()))
        out = subprocess.run(["lake", "build", "Text." + due[5:-5]], cwd=HERE, capture_output=True, text=True); out = out.stdout + out.stderr
    finally: path.write_bytes(whole)
    line = next((l for l in out.splitlines() if l.startswith("error: Text/")), ""); ok = line.startswith("error: " + due); good += ok
    print("noticed" if ok else "NOT AS DUE", what, "|", line[:110], flush=True)
print(good, "of", len(rows))
