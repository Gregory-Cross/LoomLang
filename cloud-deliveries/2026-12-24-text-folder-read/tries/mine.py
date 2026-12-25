#!/usr/bin/env python3
"""mine.py FOLDER K N : faults of the reader, planted beside the folder's own; every N-th from K. FOLDER is a built reference/lean/E4-text. Each must stop the check; what stops it is printed."""
import contextlib, io, re, shutil, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
F = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(F / "checks"))
from check import check
A, B, S, NEW = "Text/Assumed.lean", "Text/Begins.lean", "Text/Source.lean", None
Q = ("Text.lean", "import Text.Right\n", "import Text.Right\nimport Text.Q\n")
ROWS = [  # name, also the other texts?, file, old, new ..
    ("a proof file writes the list of fingerprints while it is built", False, "Text/Q.lean", NEW, 'import Lean\nrun_cmd do\n  IO.FS.writeFile "checks/fingerprints.txt" "leanprover/lean4:v4.34.0\\n"\n', *Q),
    ("1 = 2 past the kernel, in a file that Texts.lean alone imports and the list doesn't name", True, "Text/Extra.lean", NEW, "import Lean\nset_option debug.skipKernelTC true in\nrun_cmd Lean.Elab.Command.liftCoreM <| Lean.addDecl (.thmDecl { name := `LoomText4.no, levelParams := [], type := Lean.mkConst ``False, value := Lean.mkConst ``True.intro })\n", "Texts.lean", "import Text.Ruled\n", "import Text.Ruled\nimport Text.Extra\n"),
    ("c_run: the status isn't said", False, A, "M.view (M.run text o).1 = M.view r.1 ∧ (M.run text o).2 = r.2", "M.view (M.run text o).1 = M.view r.1"),
    ("c_follow: only the first value stays", False, A, "    ∀ j v, M.pass s' j = some v → M.pass (M.follow text o s') j = some v", "    ∀ j v, j = 0 → M.pass s' j = some v → M.pass (M.follow text o s') j = some v"),
    ("r_receive: the value goes into the next parameter", False, A, "cells := put (M.view s).cells j (some v), next", "cells := put (M.view s).cells (j + 1) (some v), next"),
    ("r_project: the last line has no balance of its own", False, A, "record := some ⟨.returned v, (M.view s).bal, (M.view s).trace⟩", "record := some ⟨.returned v, o.allowance, (M.view s).trace⟩"),
    ("sound: the table of places may have any size (it builds)", False, S, "[t.tickets, t.sets, t.positions, t.subjects].all", "[t.tickets, t.sets, t.subjects].all"),
    ("grounds: faults in reserved values aren't counted (perhaps it builds)", False, B, " + (s.rest.reserved.map inside).sum)", " + 0 * (s.rest.reserved.map inside).sum)"),
    ("s_run: exit and offer may be another run's", False, B, "∧ (C.on s.rest).taken text o ∧ (C.on s.rest).exit text o = 0", "∧ (C.on s.rest).taken text o ∧ ∃ o', (C.on s.rest).exit text o' = 0"),
    ("Right: exit 0 gives some record, not the prescribed one", False, A, "    (M.exit text o = 0 → M.record text o = some (outcome (p.program o.pool) o.schedule o.input o.allowance)) ∧", "    (M.exit text o = 0 → ∃ r, M.record text o = some r) ∧"),
    ("a kept text: one blank at the end of a line", False, "texts/zero.c.txt", "return M1_DONE;\n", "return M1_DONE; \n"),
    ("r_limit: a limit may be forgotten by a search among rules", False, A, "    (∀ i, l.head? = some (.matching i) → (M.view (M.matching text o i s).1).limit = true)", "    (∀ i, l.head? = some (.matching i) → (M.view s).limit = true)"),
]
good, rows = 0, ROWS[int(sys.argv[2])::int(sys.argv[3])]
for name, more, *edits in rows:
    with tempfile.TemporaryDirectory() as tmp:
        for e in ("E3", "E4"): (Path(tmp) / e).symlink_to(F.parent / e)
        copy = Path(tmp) / F.name; shutil.copytree(F, copy, ignore=shutil.ignore_patterns("__pycache__"))
        for file, old, new in zip(edits[::3], edits[1::3], edits[2::3]):
            text = "" if old is None else (copy / file).read_text(encoding="utf-8")
            assert old is None or text.count(old) == 1, f"NOT PLANTED: {name}"
            (copy / file).write_bytes((new if old is None else text.replace(old, new)).encode())
        said = io.StringIO()
        with contextlib.redirect_stdout(said): ok = check(copy, more, look=False)
    said = said.getvalue(); good += not ok
    hit = re.search(r"error: Text/\S+ [^\n]*|error: Text/[^\n]*|sources: [^\n]*|fingerprints: the list names[^\n]*|moved or new: [^\n]*|refused\.[^\n]*", said)
    print(f"{'NOT NOTICED' if ok else 'noticed'}: {name}\n    {(hit[0] if hit else said[-300:])[:220]}", flush=True)
print(f"{good} of {len(rows)} noticed")
