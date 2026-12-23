#!/usr/bin/env python3
"""Small cases for each change that MEND.patch makes in Borrow.lean, with the command before and after it.

    borrows.py BEFORE AFTER     two Borrow.lean; `lean` must be on the path"""
import os, subprocess, sys, tempfile
from pathlib import Path

HEAD, END = "namespace LoomO3\n", "end LoomO3\n"
W = "def w : Nat := 2\n"
CASES = [  # title, old text, borrow, what follows, wanted output or None for "must stop"
    ("definitions: a theorem behind `open … in` is left out", HEAD + W + "open Nat in\n/-- d -/\ntheorem t : w = 2 := rfl\n" + END, 'definitions "P"', "theorem LoomN4.t : LoomN4.w = 2 := rfl\n#eval LoomN4.w", "2"),
    ("definitions: a def behind `set_option … in` comes along", HEAD + "set_option maxRecDepth 1000 in\ndef u : Nat := 3\n" + END, 'definitions "P"', "#eval LoomN4.u", "3"),
    ("without: a name behind two `… in`", HEAD + W + "open Nat in\nset_option maxRecDepth 1000 in\ntheorem t : w = 2 := rfl\n" + END, '"P" without t', "theorem LoomN4.t : LoomN4.w = 2 := rfl\n#eval LoomN4.w", "2"),
    ("until: a name that stands twice", HEAD + "def v : Nat := 6\nnamespace In\ndef w : Nat := 5\nend In\n" + W + END, '"P" until w', "", None),
    ("a name that stands twice, but isn't used", HEAD + W + "namespace In\ndef w : Nat := 5\nend In\ndef v : Nat := 6\n" + END, '"P" until v', "#eval LoomN4.In.w", "5"),
    ("definitions: an instance without a name", HEAD + W + "structure S where n : Nat\ninstance : Inhabited S := ⟨⟨1⟩⟩\n" + END, 'definitions "P"', "", None),
    ("definitions: an instance with a name", HEAD + W + "structure S where n : Nat\ninstance foo : Inhabited S := ⟨⟨1⟩⟩\n" + END, 'definitions "P"', "#eval (LoomN4.foo).default.n", "1"),
    ("definitions: an attribute line", HEAD + W + "theorem t : w = 2 := rfl\nattribute [simp] t\n" + END, 'definitions "P"', "", None),
    ("definitions: an example is left out", HEAD + W + "example : w = 2 := rfl\n" + END, 'definitions "P"', "#eval LoomN4.w", "2"),
    ("definitions: an inner namespace is left out, and the name moves", HEAD + "namespace In\ndef v : Nat := 5\nend In\n" + END, 'definitions "P"', "#eval LoomN4.v", None),
    ("definitions: an `open` is left out, and a name means something else", "def Zed.k : Nat := 1\ndef LoomN4.k : Nat := 9\nnamespace LoomO3\nopen Zed\ndef j : Nat := k\n" + END, 'definitions "P"', "#eval LoomN4.j", "1"),
    ("reading: words only in what isn't borrowed", HEAD + W + "def v : Nat := 6\n" + END, '"P" until v reading "6" as "7"', "", None),
    ("reading: words in what is borrowed", HEAD + W + "def v : Nat := 6\n" + END, '"P" reading "6" as "7"', "#eval LoomN4.v", "7"),
    ("reading: the second word stands only after the first change", HEAD + W + END, '"P" reading ":= 2" as ":= 3" reading "3" as "4"', "#eval LoomN4.w", "4"),
    ("reading: a name that `without` leaves out", HEAD + W + "def v : Nat := 6\n" + END, '"P" reading "6" as "7" without v', "", None),
    ("CRLF in the old text", (HEAD + "/-- d\ne -/\n" + W + "theorem t : w = 2 := by\n  rfl\n" + END).replace("\n", "\r\n"), '"P"', "#eval LoomN4.w", "2"),
]


def lean(folder, *args):
    p = subprocess.run(["lean", *args], cwd=folder, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "LEAN_NUM_THREADS": "1", "LEAN_PATH": str(folder)})
    return p.returncode, (p.stdout + p.stderr).strip()


bad = [0, 0]
rows = {}
for side, file in enumerate(sys.argv[1:3]):
    with tempfile.TemporaryDirectory() as tmp:
        top = Path(tmp)
        (top / "Borrow.lean").write_bytes(Path(file).read_bytes())
        assert lean(top, "-o", "Borrow.olean", "Borrow.lean")[0] == 0
        (top / "O3/LoomO3").mkdir(parents=True); (top / "N4/LoomN4").mkdir(parents=True)
        for title, old, borrow, after, want in CASES:
            (top / "O3/LoomO3/A.lean").write_bytes(old.encode())
            words = borrow.replace('"P"', '"O3/LoomO3/A.lean"')
            head = "import Borrow\n" + (old.split("namespace LoomO3")[0] if old.startswith("def Zed") else "")
            (top / "N4/LoomN4/B.lean").write_text(head + ("namespace LoomN4\n" if "definitions" in words else "") + f"borrow {words}\n" + ("end LoomN4\n" if "definitions" in words else "") + after + "\n", encoding="utf-8")
            code, out = lean(top, "N4/LoomN4/B.lean")
            good = (code != 0) if want is None else (code == 0 and out == want)
            bad[side] += not good
            rows.setdefault(title, []).append((good, out.split("\n")[0].split("error: ")[-1][:150]))
for title, two in rows.items():
    print(f"{'ok ' if two[1][0] else 'BAD'} (before {'ok' if two[0][0] else 'BAD'}) {title}\n      {two[1][1]}")
print(f"{len(CASES)} cases; not as wanted: before {bad[0]}, after {bad[1]}")
