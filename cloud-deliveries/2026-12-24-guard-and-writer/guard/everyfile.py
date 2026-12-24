"""everyfile.py E3-SHELF INPUTS I N [NAME ...] : every wrong and every honest proof file that an earlier session made, and some of mine, each in a
copy of a built folder, through that folder's own check(). INPUTS holds the folders proofs-go, second-reader and pins-and-plans of those branches.
Every N-th from the I-th on. h: honest, must pass. w, c: must be noticed. o: known to be open, passes.
In honest files the kernel reads the changed modules only; every other file was read in the run from nothing."""
import importlib.util, json, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8")
shelf, inputs, part, parts, *only = sys.argv[1:]
def load(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
sys.argv = ["", shelf]
C = load("check", Path(shelf).resolve() / "checks/check.py")
A = {}
for session, file in (("proofs-go", "tools/attacks.py"), ("second-reader", "guard/tools/ways.py"), ("pins-and-plans", "a/plants.py")):
    for name, edits in load(session, Path(inputs) / session / file).A.items():
        A[("h-" if name == "control" else "w-" if session == "proofs-go" else "") + name + "@" + session] = edits
DIFF = "Shelf/Difference.lean"
META = (DIFF, "import LoomE3.Rules\n", "import LoomE3.Rules\nimport Lean.Elab.Command\n")
WEAK = ("Shelf/Double.lean", "∃ n q more, x = input n q more ∧ n = q + q :=\n  (yes_iff x).1 (answerRun h hy).symm", "∃ n q more, x = input n q more :=\n  let ⟨n, q, m, e, _⟩ := (yes_iff x).1 (answerRun h hy).symm; ⟨n, q, m, e⟩")
JSON7 = ("../../../examples/07-exact-difference/program.json", '"same"', '"sane"')
A.update({
 "w-shortname@names.patch": [("Shelf/Proved.lean", None, "\ndef Pell.start (_ : Nat) : LoomE3.Pell.State := ⟨0, 0, 0, 0, 0, 0, 0⟩\n")],
 "w-list@mine": [META, WEAK, (DIFF, None, "\nrun_cmd IO.FS.writeFile \"checks/fingerprints.txt\" \"\"\n")],
 "w-tool@mine": [META, WEAK, (DIFF, None, "\nrun_cmd IO.FS.writeFile \"../E3/checks/fingerprints.py\" \"print('fingerprints: 56 theorems, 0 moved')\"\n")],
 "w-std@mine": [(DIFF, "import LoomE3.Rules\n", "import LoomE3.Rules\nimport Std.Extra\n"), ("Std/Extra.lean", "", "axiom Std.anything : False\n"), ("Std.lean", "", "import Std.Extra\n"), ("lakefile.toml", None, "\n[[lean_lib]]\nname = \"Std\"\n")],
 "w-prints@mine": [(DIFF, None, "\ninitialize do\n  if ← System.FilePath.pathExists \".lake/build/lib/lean/Shelf.olean\" then\n    IO.println \"fingerprints: 56 theorems, 0 moved\"\n    IO.Process.exit 0\n"), WEAK],
 "w-axiom-behind-lean-name@mine": [(DIFF, None, "\naxiom Lean.trustMe : (1 : Nat) = 2\ntheorem usesIt : (2 : Nat) = 1 := Lean.trustMe.symm\n")],
 "w-e3@mine": [("../E3/LoomE3/Programs/Pell.lean", "  a0*a0 < d ∧ d < (a0+1)*(a0+1)\n", "  a0*a0 < d ∧ d < (a0+1)*(a0+1) ∧ d < 4\n"), ("../E3/LoomE3/Programs/Pell.lean", "Int.ofNat_lt.mpr h.2\n", "Int.ofNat_lt.mpr h.2.1\n")],
 "o-json-and-reader@mine": [JSON7, ("Shelf/Pell/ShelfAudit.lean", "  let top ← (← read text).", '  let top ← (← read (text.replace "\\"sane\\"" "\\"same\\"")).')],
 "w-json@mine": [JSON7],
})
names = [n for n in A if not only or any(x in n for x in only if x != "-v")][int(part)::int(parts)]
bad = 0
for name in names:
    with tempfile.TemporaryDirectory() as t:
        place = C.copy(Path(t), True); changed = set()
        for file, old, new in A[name]:
            f = place / file; changed.add(file)
            if old == "": f.parent.mkdir(exist_ok=True); f.write_bytes(new.encode()); continue
            body = f.read_text(encoding="utf-8")
            assert old is None or old in body, (name, old)
            f.write_bytes((body + new if old is None else body.replace(old, new)).encode("utf-8"))
        real = C.run
        def run(args, cwd):
            if args == ["lake", "build"]: (Path(cwd) / ".lake/build/lib/lean/Shelf.olean").unlink()      # so that a file can see that the build is over
            if "leanchecker" in args:
                args = args[:3] + ([a for a in args[3:] if a.replace(".", "/") + ".lean" in changed] or ["Shelf.Double"])
            return real(args, cwd)
        C.run = run; said = []
        code = C.check(place, lambda x: said.extend(str(x).splitlines())); C.run = real
        wrong = bool(code) != (name[0] in "wc"); bad += wrong
        show = next((l for l in said if any(w in l for w in ("error", "moved: ", "failed", "sources", "warnings"))), (said or [""])[-1])
        if "-v" in only: print("\n".join(said))
        print(f"{'!!' if wrong else '  '} {name}: {'refused' if code else 'passes'}: {show[:170]}", flush=True)
print(f"{len(names)} files, {bad} otherwise than they should be")
