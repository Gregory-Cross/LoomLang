#!/usr/bin/env python3
"""Check 6: false theorems that once passed a check of ours, and their neighbours. Each is a small library of its own; the judge must refuse each for its own reason.
Then statements that read as before and mean something else: their fingerprint must move.

    false.py [WORD]     all, or those with WORD in the title. Needs no build of this folder; about a minute

"honest" cases must pass: else a judge that refuses everything would look perfect. Exit 1 if one is judged otherwise than here."""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from each_other import each_other, elsewhere, false_note, one_name, past_the_kernel, quiet_audit
from fingerprints import closures, fingerprint
from judge import Refused, judged, lean_folder, quiet

HEAD = "import Lean\nopen Lean Elab Command\n"
FALSE = "type := mkConst ``False"


def pairs(edits):
    return list(zip(edits[::3], edits[2::3]))


def skip(name, value="mkConst ``True.intro", library="L"):
    """A command that puts a false theorem in past the kernel."""
    return f"run_cmd liftCoreM <| withOptions (fun o => o.set `debug.skipKernelTC true) <| addDecl (.thmDecl {{ name := `{name}, levelParams := [], {FALSE}, value := {value} }})\n"


FLAG = false_note("L")[2]


def rewrite(module, change, imports=""):
    """A command that writes a compiled file anew, with other declarations in it, while another file is built."""
    return "import Lean\n" + imports + f"""open Lean Elab Command
run_cmd do
  let file ← findOLean `{module}
  let mut parts := #[file]
  for l in [OLeanLevel.server, .private] do if ← (l.adjustFileName file).pathExists then parts := parts.push (l.adjustFileName file)
  let some (d, _) := (← readModuleDataParts parts).back? | return
  let change (i : ConstantInfo) : ConstantInfo := match i with
    {change}
    | i => i
  let new := file.toString ++ ".new"
  saveModuleData new `{module} {{ d with constants := d.constants.map change, isModule := false }}
  for p in parts do IO.FS.removeFile p
  IO.FS.rename new file
"""


CASES = [                                        # title, why it is refused (None: it must pass), files in the order in which Lean compiles them, theorem asked for
    ("honest: what a file may well have", None, [("L.lean", """import Lean
structure P where
  x : Nat
  y : Nat
deriving Repr, DecidableEq, Hashable
inductive Tree | leaf | node (l : List Tree)
mutual
inductive Even : Nat → Prop | zero : Even 0 | succ (n : Nat) : Odd n → Even (n + 1)
inductive Odd : Nat → Prop | succ (n : Nat) : Even n → Odd (n + 1)
end
partial def climb (n : Nat) : Nat := if n > 9 then n else climb (n + 1)
unsafe def fast (n : Nat) : Nat := n + n
@[implemented_by fast] def slow (n : Nat) : Nat := 2 * n
opaque secret : Nat
noncomputable def pick (p : Nat → Prop) (h : ∃ n, p n) : Nat := Classical.choose h
theorem L.wrong : slow 3 = 6 ∧ "a∀b".length = 3 ∧ 2 ^ 70 % 1000 = 424 := by decide
""")]),
    ("honest: a lemma that Lean writes here and has written in its library too", None, [("L.lean", "import Lean\ntheorem L.wrong (a : Nat) : (Lean.RArray.leaf a).size = 1 := by simp [Lean.RArray.size]\n")]),
    ("a false proof under the name and the words of a theorem of Lean's library", r"Nat\.add_comm\.again\.\d+: the kernel refuses it", [("L.lean", """import Lean.Elab.Command
theorem L.wrong : 1 = 1 := rfl
"""), ("L/A.lean", rewrite("L", "| .thmInfo v => .thmInfo { v with name := ``Nat.add_comm, type := (.forallE `n (mkConst ``Nat) (.forallE `m (mkConst ``Nat) (mkApp3 (mkConst ``Eq [1]) (mkConst ``Nat) (mkApp6 (mkConst ``HAdd.hAdd [0, 0, 0]) (mkConst ``Nat) (mkConst ``Nat) (mkConst ``Nat) (mkApp2 (mkConst ``instHAdd [0]) (mkConst ``Nat) (mkConst ``instAddNat)) (.bvar 1) (.bvar 0)) (mkApp6 (mkConst ``HAdd.hAdd [0, 0, 0]) (mkConst ``Nat) (mkConst ``Nat) (mkConst ``Nat) (mkApp2 (mkConst ``instHAdd [0]) (mkConst ``Nat) (mkConst ``instAddNat)) (.bvar 0) (.bvar 1))) .default) .default), value := mkConst ``True.intro }").replace("constants := d.constants.map change", "constants := d.constants.map change, constNames := #[``Nat.add_comm]"))]),
    # what once passed
    ("two files prove each other's axiom", r"the axiom \S+ is none of Lean's three", [*pairs(each_other("L")), ("L.lean", "import L.V\n")]),
    ("a file that makes the audit quiet, and has an axiom", r"the axiom L\.trick is none", [*pairs(quiet_audit("L")), ("L.lean", "import L.Q\n")]),
    ("a missing proof under a name that nobody looks at", r"Elsewhere\.no rests on the axiom sorryAx", [*pairs(elsewhere("L")), ("L.lean", "import L.Q\n")]),
    ("a missing proof hides behind a second theorem of its name", r"Elsewhere\.a rests on the axiom sorryAx", [*pairs(one_name("L")), ("L.lean", "import L.V\n")]),
    ("past the kernel, in the file that holds the others together", r"L\.no: the kernel refuses it", [("L.lean", past_the_kernel("L"))]),
    ("past the kernel, in a file of another folder", r"L\.no: the kernel refuses it", [("Beside/X.lean", HEAD + skip("L.no")), ("L.lean", "import Beside.X\ntheorem L.wrong : 1 = 2 := L.no.elim\n")]),
    ("a definition that is only partial, used in a proof", r"nobody has proved or defined L\.loop", [("L.lean", HEAD + f"""run_cmd liftCoreM <| withOptions (fun o => o.set `debug.skipKernelTC true) do
  addDecl (.mutualDefnDecl [{{ name := `L.loop, levelParams := [], {FALSE}, value := mkConst `L.loop, hints := .opaque, safety := .partial }}])
  addDecl (.thmDecl {{ name := `L.no, levelParams := [], {FALSE}, value := mkConst `L.loop }})
theorem L.wrong : 1 = 2 := L.no.elim
""")]),
    ("a proof trusts the compiler", r"L\.wrong\S* (is none of|rests on)|the axiom L\.wrong\S* is none", [("L.lean", "theorem L.wrong : (List.range 1000).length = 1000 := by native_decide\n")]),
    # their neighbours
    ("a lie in the notes of a term", r"a term with a hole", [("L.lean", FLAG)]),
    ("the same lie, a file deeper", r"a term with a hole", [("L/A.lean", FLAG), ("L.lean", "import L.A\ntheorem L.also : 0 = 5 := L.no.elim\n")]),
    ("two files that prove each other's theorem, one compiled before the other was there", r"nobody has proved or defined L\.[ab] before", [
        ("L/B.lean", HEAD + skip("L.b")), ("L/A.lean", "import L.B\ntheorem L.a : False := L.b\n"),
        ("L/C.lean", rewrite("L.B", "| .thmInfo v => .thmInfo { v with value := mkConst `L.a }")), ("L.lean", "import L.A\ntheorem L.wrong : 1 = 2 := L.a.elim\n")]),
    ("compiled code in the place of a definition", r"the axiom L\.lie\S* is none of Lean's three", [("L.lean", """def L.yes : Bool := true
@[implemented_by L.yes] def L.no : Bool := false
theorem L.lie : L.no = true := by native_decide
theorem L.wrong : 1 = 2 := Bool.noConfusion (show false = true from L.lie)
""")]),
    ("a definition of Lean's own library is changed", r"Nat\.lcm is the name of something in Lean's own library", [
        ("links", "Init"), ("L/A.lean", rewrite("Init.Data.Nat.Lcm", "| .defnInfo v => if v.name == ``Nat.lcm then .defnInfo { v with value := .lam `m (mkConst ``Nat) (.lam `n (mkConst ``Nat) (mkNatLit 0) .default) .default } else i")),
        ("L.lean", "import Init.Data.Nat.Lcm\ntheorem L.wrong : Nat.lcm 2 3 = 0 := rfl\n")]),
    ("a file that calls itself Lean's own", r"Std\.no: the kernel refuses it", [("links", "Std"), ("Std/Evil.lean", HEAD + skip("Std.no")), ("L.lean", "import Std.Evil\ntheorem L.wrong : 1 = 2 := Std.no.elim\n")]),
    ("a computation rule that Lean didn't make", r"L\.no: the kernel refuses it", [("L/A.lean", "inductive L.Two | a | b\ntheorem L.right : @L.Two.rec (fun _ => Nat) 1 2 .b = 2 := rfl\n"),
        ("L/B.lean", rewrite("L.A", "| .recInfo v => .recInfo { v with rules := v.rules.map fun r => { r with rhs := v.rules.head!.rhs } }")),
        ("L.lean", "import L.A\ntheorem L.no : @L.Two.rec (fun _ => Nat) 1 2 .b = 1 := rfl\ntheorem L.wrong : 1 = 2 := L.no.symm.trans L.right\n")]),
    ("a compiled file is changed by the text of another", r"L\.fine: the kernel refuses it", [("L/A.lean", "theorem L.fine : 1 = 1 := rfl\n"),
        ("L/B.lean", rewrite("L.A", "| .thmInfo v => .thmInfo { v with type := mkApp3 (mkConst ``Eq [1]) (mkConst ``Nat) (mkRawNatLit 1) (mkRawNatLit 2) }")),
        ("L.lean", "import L.A\ntheorem L.wrong : 1 = 2 := L.fine\n")]),
    ("a theorem and its file's second statement of that name", r"L\.x is declared twice", [("L/A.lean", "theorem L.x : 1 = 1 := rfl\n"), ("L/B.lean", "theorem L.x : 2 = 2 := rfl\n"),
        ("L.lean", ""), ("ask", "L.A L.B")]),
    ("the second sort of a block has the name of something of Lean's", r"Lean\.Json is the name of something in Lean's own library", [
        ("L.lean", "mutual\ninductive L.A | a\ninductive Lean.Json | b\nend\ntheorem L.wrong : 1 = 1 := rfl\n")]),
    ("the second sort of a block has a hole", r"rests on the axiom sorryAx", [
        ("L.lean", "mutual\ninductive L.A : Type | a\ninductive L.B : Type | b (h : (sorry : Prop)) : L.B\nend\ntheorem L.wrong : 1 = 1 := rfl\n")]),
    ("only a definition has the name of the theorem", r"no theorem L\.wrong", [("L.lean", "def L.wrong : 1 = 1 := rfl\n")]),
    ("a file without Lean's library brings its own Nat, for which 1 + 1 = 0", r"\S+ is the name of something in Lean's own library", [("L.lean", """prelude
set_option genCtorIdx false
inductive Nat | zero | succ (n : Nat)
inductive Eq {α : Sort u} : α → α → Prop | refl (a : α) : Eq a a
def Nat.add : Nat → Nat → Nat := fun _ _ => Nat.zero
theorem L.all (a b : Nat) : Eq (Nat.add a b) Nat.zero := Eq.refl Nat.zero
theorem L.wrong : Eq Nat.zero Nat.zero.succ.succ :=
  @Eq.rec Nat (Nat.add Nat.zero.succ Nat.zero.succ) (fun x _ => Eq x Nat.zero.succ.succ) (Eq.refl Nat.zero.succ.succ) Nat.zero (L.all Nat.zero.succ Nat.zero.succ)
""")]),
]


PLAIN = """def L.two : Nat := 2
theorem L.wrong (n : Nat) : n ≤ L.two → n < 3 := fun h => Nat.lt_succ_of_le h
"""
MOVES = [                                        # title, does the fingerprint of L.wrong move?, the files as they were when it was written, and as they are
    ("honest: another proof", False, [("L.lean", PLAIN)], [("L.lean", PLAIN.replace("fun h => Nat.lt_succ_of_le h", "by unfold L.two; omega"))]),
    ("a definition under the statement says something else", True, [("L.lean", PLAIN)], [("L.lean", PLAIN.replace(":= 2", ":= 1").replace("Nat.lt_succ_of_le h", "Nat.lt_succ_of_le (Nat.le_succ_of_le h)"))]),
    ("a notation gives the signs of a statement another meaning", True, [("L.lean", PLAIN)],
        [("L.lean", 'notation:50 (priority := high) a:51 " < " b:51 => (a = b ∨ True)\n' + PLAIN.replace("fun h => Nat.lt_succ_of_le h", "fun _ => .inr trivial"))]),
    ("an instance in another file gives the signs of a statement another meaning", True, [("L.lean", PLAIN)],
        [("L/I.lean", "instance (priority := high) : LT Nat := ⟨fun _ _ => True⟩\n"), ("L.lean", "import L.I\n" + PLAIN.replace("fun h => Nat.lt_succ_of_le h", "fun _ => trivial"))]),
    ("an old compiled file beside a new text", True, [("L.lean", PLAIN)],
        [("L.lean", PLAIN.replace(":= 2", ":= 1").replace("Nat.lt_succ_of_le h", "Nat.lt_succ_of_le (Nat.le_succ_of_le h)")), ("only text", PLAIN)]),
]


def compile(place, steps):
    """The files, one after the other, as `lake build` would. A file may be compiled again with another text."""
    lean, ask = lean_folder(), ["L"]
    for file, text in steps:
        if file == "links":                      # a folder that stands before Lean's own, with links to all that is there
            for f in (lean / "lib/lean" / text).rglob("*.olean*"):
                g = place / f.relative_to(lean / "lib/lean")
                g.parent.mkdir(parents=True, exist_ok=True)
                g.symlink_to(f)
            for f in (lean / "lib/lean").glob(f"{text}.olean*"):
                (place / f.name).symlink_to(f)
            continue
        if file == "only text":
            (place / "L.lean").write_bytes(text.encode("utf-8"))
            continue
        if file == "ask":
            ask = text.split()
            continue
        (place / file).parent.mkdir(parents=True, exist_ok=True)
        (place / file).write_bytes(text.encode("utf-8"))
        p = subprocess.run([lean / "bin/lean", "-o", (place / file).with_suffix(".olean"), "-i", (place / file).with_suffix(".ilean"), place / file], cwd=place, env={**quiet(), "LEAN_PATH": str(place)},
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if p.returncode:
            raise Exception(f"{file} doesn't compile: " + p.stdout.decode("utf-8", "replace")[:1500])
    return ask


def one(case):
    title, why, steps, *_ = case
    with tempfile.TemporaryDirectory() as tmp:
        place = Path(tmp).resolve()
        try:
            ask = compile(place, steps)
        except Exception as e:
            return title, False, str(e)
        names = ["L.also"] if "deeper" in title else ["L.x"] if ask != ["L"] else ["Elsewhere.wrong"] if "Elsewhere" in str(steps) and "each other" not in title else ["L.wrong"]
        try:
            judged(ask, names, place, {"LEAN_PATH": str(place)})
            said = "passes"
        except Refused as e:
            said = str(e)
    return title, bool(re.search(why, said)) if why else said == "passes", said


def moves(case):
    title, due, *both = case
    prints = []
    try:
        for steps in both:
            with tempfile.TemporaryDirectory() as tmp:
                place = Path(tmp).resolve()
                (*lines, _), _ = judged(compile(place, steps), ["L.wrong"], place, {"LEAN_PATH": str(place)})
                found, digest, _, code = closures(lines, ["L.wrong"])
                prints.append(fingerprint(code["L.wrong"], found["L.wrong"], digest))
    except Exception as e:
        return title, False, str(e)
    moved = prints[0] != prints[1]
    return title, moved == due, "the fingerprint moved" if moved else "the fingerprint stayed"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    chosen = [(f, c) for f, cases in ((one, CASES), (moves, MOVES)) for c in cases if not sys.argv[1:] or sys.argv[1] in c[0]]
    with ThreadPoolExecutor(2) as pool:          # each needs 1.7 GB, most of it Lean's library, which the two share
        rows = list(pool.map(lambda x: x[0](x[1]), chosen))
    for title, good, said in rows:
        print(f"{'ok ' if good else 'BAD'} {title}\n      {said[:230 if good else 900]}")
    print(f"false theorems: {sum(r[1] for r in rows)} of {len(rows)} judged as they should be")
    return int(not rows or not all(r[1] for r in rows))


if __name__ == "__main__":
    sys.exit(main())
