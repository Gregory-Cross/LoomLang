#!/usr/bin/env python3
"""Does the check notice a fault?  Each fault is planted in a copy, and must be noticed by the step that is due. For those who change this folder.

    python3 -B checks/faults.py                 those that need the theorem and the four short texts only
    python3 -B checks/faults.py --texts         also those in the other texts, which need more memory
    python3 -B checks/faults.py --only=WORDS    those whose name has them (a regular expression)
    python3 -B checks/faults.py --list          their names

After a build of this folder. A fault of the last group builds, and only the kernel or a fingerprint can notice it."""
import contextlib, io, re, shutil, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE / "checks"))
from check import check, run

CTEXT, SOURCE, ASSUMED, BESIDE, RIGHT, MODEL, AUDIT = "Text/CText.lean", "Text/Source.lean", "Text/Assumed.lean", "Text/Beside.lean", "Text/Right.lean", "Text/Model.lean", "checks/Audit.lean"
CALLED, TWICE, LATER, THREE, RULES, RULED = "Text/Called.lean", "Text/Twice.lean", "Text/Later.lean", "Text/Three.lean", "Text/Rules.lean", "Text/Ruled.lean"
BEGINS, DIGEST, ANSWERS, REAL = "Text/Begins.lean", "Text/Digest.lean", "Text/Answers.lean", "Text/Real.lean"
SUM, TURNS, SEVEN, TWO, COUNT, SHELF, ZERO = (f"texts/{n}.c.txt" for n in ("sum", "turns", "seven", "two", "count", "shelf", "zero"))
HAND, MORE = "if(!a1_hand(r,&f,18,pass)) goto stop;", "  r_exit : "
Q = ("Text.lean", "import Text.Right\n", "import Text.Right\nimport Text.Q\n")      # the new file is imported
NOTE = """import Lean
open Lean Elab Command
/- Lean notes in each term whether it has open variables, and its kernel believes the note. Here the note of `id h` is a lie, where h : False is the variable
of a function that was checked a moment ago; the kernel remembers that `id h` proves False. -/
run_cmd liftCoreM do
  let no := mkConst ``False
  for n in List.range 9 do
    let e := mkApp2 (mkConst ``id [.zero]) no (.fvar ⟨.num `_kernel_fresh n⟩)
    let note : UInt64 := e.data
    let lie : Expr := unsafe unsafeCast (Lean.Expr.app._impl (note &&& 0xFFFFFEFFFFFFFFFF : UInt64) e.appFn! e.appArg!)
    let v := Expr.letE `g (.forallE `h no no .default) (.lam `h no (mkApp2 (mkConst ``id [.zero]) no (.bvar 0)) .default) lie false
    if let .ok env := (← getEnv).addDeclCore 0 0 (.thmDecl { name := `LoomText4.no, levelParams := [], type := no, value := v }) none then
      setEnv env
      return
theorem LoomText4.wrong : 1 = 2 := LoomText4.no.elim
"""
FAULTS = [  # name; the file whose build must stop, or "last" for the last step; a word of the message; then file, old, new, perhaps more than once
    ("text: edition 3 in the image", CALLED, "decide", SUM, "written,3,0,4,", "written,3,0,3,"),
    ("text: `shl` and `shr` exchanged", LATER, "decide", SEVEN, "NULL,SHL,", "NULL,SHR,"),
    ("text: the operands of `divmod` exchanged", LATER, "decide", SEVEN, "args_6[]={4,5}", "args_6[]={5,4}"),
    ("text, driver: two ways exchanged", TWICE, "decide", TURNS, "if(call==18) { if(!definition_2(r,caller,18,pass))", "if(call==18) { if(!definition_1(r,caller,18,pass))"),
    ("text, driver: a way is missing", TWICE, "decide", TURNS, "else if(call==18) { if(!definition_2(r,caller,18,pass)) return false; }\n", ""),
    ("text, driver: it isn't used", TWICE, "decide", TURNS, "if(!group_1(r,&f,3,pass)) goto stop; }", "if(!definition_1(r,&f,3,pass)) goto stop; }"),
    ("text, driver: its array is too small", TWICE, "decide", TURNS, "(run *r,activation *caller,size_t call,cell *given) {\ncell pass[2];\na1_carry(r,call,given,pass,2);", "(run *r,activation *caller,size_t call,cell *given) {\ncell pass[1];\na1_carry(r,call,given,pass,1);"),
    ("text, driver: it goes round once", TWICE, "decide", TURNS, "} while((call=r->handed));", "} while(0);"),
    ("text, hand: a parameter stays", TWICE, "decide", TURNS, "if(!a1_release(r,&f,0,false)) return false;\nif(!a1_hand(r,&f,18,pass)) goto stop;", "if(!a1_hand(r,&f,18,pass)) goto stop;"),
    ("text, hand: no return behind it", TWICE, "decide", TURNS, "if(!a1_hand(r,&f,18,pass)) goto stop;\nreturn true;\n", "if(!a1_hand(r,&f,18,pass)) goto stop;\n"),
    ("text, hand: another row", TWICE, "decide", TURNS, "if(!a1_hand(r,&f,18,pass))", "if(!a1_hand(r,&f,32,pass))"),
    ("reader: a driver prints another copy", TWICE + "|" + THREE, "decide", CTEXT, 'c!"a1_carry(r,call,given,pass," ++ num d.room', 'c!"a1_carry(r,call,given,pass," ++ num (d.room + 1)'),
    ("reader: AND is read as `or`", BESIDE, "", SOURCE, "| .prim .band => .band | .prim .bor => .bor", "| .prim .band => .bor | .prim .bor => .band"),
    ("layout: `root` hands over too", RIGHT, "", SOURCE, "⟨f, a, [], !root⟩ n", "⟨f, a, [], true⟩ n"),
    ("layout: what is handed over keeps the variables", BESIDE, "", SOURCE, "    else if z.hands then\n      .orStop (.tail i) :: ((z.held ++ (List.range z.arity).reverse).map", "    else if z.hands then\n      .orStop (.tail i) :: (((List.range z.arity).reverse).map"),
    ("drivers: a way that is missing passes", RIGHT, "", SOURCE, "    (given.getD g []).all fun (j, h) => t.road d.number j = some h", "    (given.getD g []).all fun (j, h) => t.road d.number j = some h || j = j"),
    ("drivers: the first call isn't looked at", RIGHT, "", SOURCE, "  | some G => t.road G i = some g\n", "  | some G => t.road G i = some g || g = g\n"),
    ("drivers: the room isn't looked at", AUDIT, "too little room", SOURCE, "| some r => r.arity ≤ d.room |", "| some r => r.arity ≤ r.arity + d.room |"),
    ("drivers: two may have one number", AUDIT, "two of one number", SOURCE, "  (t.drivers.map (·.number)).Nodup &&\n", "  (t.drivers.map (·.number)).length = t.drivers.length &&\n"),
    ("C's meaning: a driver returns after one call", RIGHT, "", ASSUMED, "via = none ∨ st ≠ .done ∨ (M.view s').next = 0 →", "via = none ∨ st ≠ .done ∨ (M.view s').next ≠ 0 →"),
    ("C's meaning: the next definition has the frame of the last", RIGHT, "", ASSUMED, "M.view (M.follow text o s') = { M.view s' with cells := fun _ => none } ∧", "(M.view (M.follow text o s')).said = (M.view s').said ∧"),
    ("statement: the record of a run with one more work", RIGHT, "", ASSUMED, "o.schedule o.input o.allowance)) ∧\n    ((M.view", "o.schedule o.input ⟨o.allowance.W + 1, o.allowance.C⟩)) ∧\n    ((M.view"),
    ("statement: also for starts that the language refuses", RIGHT, "", ASSUMED, "(p.program o.pool).enters o.schedule o.input = true → M.taken", "True → M.taken"),
    ("supposition: exit 0 also at the limit of nested calls, as in edition 3", RIGHT, "", ASSUMED, "(M.run text o).2 = .done ∧ (M.view (M.run text o).1).limit = false\n", "(M.run text o).2 = .done\n"),
    ("supposition: `a1_hand` leaves the row unsaid", BESIDE, "", ASSUMED, "with cells := fun _ => none, next := i })", "with cells := fun _ => none })"),
    ("supposition: the first argument doesn't take the call", RIGHT, "", ASSUMED, ", next := if j = 0 then 0 else (M.view s).next }", " }"),
    ("layout: a choice may be declared twice", AUDIT, "a choice that is declared twice", SOURCE, " && (t.choices.map (·.1)).Nodup &&\n", " &&\n"),
    ("drivers: the room may be a number that C reads otherwise", AUDIT, "room that C reads otherwise", SOURCE, " && t.drivers.all (·.room < 2 ^ 63) &&", " &&"),
    ("rules, text: a pattern asks for one tag less", RULED, "decide", TWO, '{tags_8+0,2,2,"f.r0.p"}', '{tags_8+0,1,2,"f.r0.p"}'),
    ("rules, text: two bodies exchanged", RULED, "decide", TWO, "args_8[]={6,7}", "args_8[]={7,6}"),
    ("rules, text: a variable of the head stays full", RULED, "decide", TWO, "if(!a1_release(r,&f,4,false)) return false;\nif(!a1_release(r,&f,3,false)) return false;\n", "if(!a1_release(r,&f,4,false)) return false;\n"),
    ("rules, text: the search asks another definition's heads", RULED, "decide", COUNT, "b=a1_match(r,&f,12);", "b=a1_match(r,&f,14);"),
    ("rules, text: a jump goes behind the search", RULED, "decide", COUNT, "body:\nb=a1_match(r,&f,12); if(b<0) goto stop;\n", "b=a1_match(r,&f,12); if(b<0) goto stop;\nbody:\n"),
    ("rules, text: a body reads the other variable", RULED, "decide", TWO, 'LOCAL,0,0,8,2,"f",NULL,0,3,6', 'LOCAL,0,0,8,2,"f",NULL,0,2,6'),
    ("rules, reader: the tags of a place are counted from the first", RULED, "decide", CTEXT, "placeRows k ps (off + p.tags.length)", "placeRows k ps off"),
    ("rules, layout: a jump empties the head's variables in another order", RULES, "", SOURCE, "held := r.cells z.arity }", "held := (r.cells z.arity).reverse }"),
    ("rules, layout: a definition that may not match passes", RULES, "", SOURCE, "rs.any Ruling.free && rs.all fun r =>", "rs.all fun r =>"),
    ("rules, layout: the variables lie on the parameters", RULES, "", SOURCE, "placesOf ch d k a r.head)]", "placesOf ch d k (a - a) r.head)]"),
    ("rules, C's meaning: a constructor without a payload takes any", RULES, "", ASSUMED, "  | some (.tuple []), none => some []", "  | some _, none => some []"),
    ("rules, C's meaning: the last head that fits", RULES, "", ASSUMED, "    | some l => some (k, l)\n    | none => t.firstHead cells hs (k + 1)", "    | some l => some ((t.firstHead cells hs (k + 1)).getD (k, l))\n    | none => t.firstHead cells hs (k + 1)"),
    ("rules, supposition: `a1_match` gives the number of the next body", RULES, "", ASSUMED, "((M.matching text o i s).2 = some k ∧", "((M.matching text o i s).2 = some (k + 1) ∧"),
    ("rules, supposition: the variables stay empty", RULES, "", ASSUMED, "with cells := fill (M.view s).cells (xs.map (·.1)) (xs.map (·.2)) })", "with cells := (M.view s).cells })"),
    ("rules, supposition: `a1_match` never meets a limit, which is more than is needed", MODEL, "", ASSUMED, "  r_exit : ", "  r_more : ∀ {text o t}, M.Taken text o t → ∀ i s, (M.view (M.matching text o i s).1).limit = (M.view s).limit\n  r_exit : ", MODEL, "  r_exit := by", "  r_more T i s := by\n    show (modelMatching w _ i s.m).1.limit = s.m.limit\n    unfold modelMatching; repeat' split\n    all_goals rfl\n  r_exit := by"),
    ("supposition: `a1_hand` never meets a limit, which is more than is needed", MODEL, "", ASSUMED, "  r_exit : ", "  r_more : ∀ {text o t}, M.Taken text o t → ∀ i s, (M.view (M.call text o (.hand i) s).1).limit = (M.view s).limit\n  r_exit : ", MODEL, "  r_exit := by", "  r_more T i s := by\n    show (modelCall w _ _ (.hand i) s).1.limit = s.m.limit\n    unfold modelCall; repeat' split\n    all_goals rfl\n  r_exit := by"),
    ("supposition: a limit from the beginning, which contradicts the others", MODEL, "", ASSUMED, "  r_exit : ", "  r_more : ∀ {text o t}, M.Taken text o t → (M.view (M.atRoot text o)).limit = true\n  r_exit : ", MODEL, "  r_exit := by", "  r_more T := rfl\n  r_exit := by"),
    ("grounds: a missing allowance is none", ANSWERS, "", BEGINS, "(if s.rest.work.isNone || s.rest.construction.isNone then 1 else 0)", "(if s.rest.work.isNone && s.rest.construction.isNone then 1 else 0)"),
    ("grounds: an unknown place is none", ANSWERS, "", BEGINS, "(if s.rest.linked && !t.selects f x then 1 else 0)", "(if s.rest.linked && t.selects f x then 1 else 0)"),
    ("grounds: a handle that isn't admitted is none", ANSWERS, "", BEGINS, "(if s.label.isNone then 1 else 0)", "(if s.label.isNone then 0 else 0)"),
    ("grounds: a value's cases aren't looked at", BEGINS, "", BEGINS, "(((s.label.map inside).getD 0) +", "(((s.label.map fun _ => 0).getD 0) +"),
    ("grounds: a number above the count passes", BEGINS, "", BEGINS, "(if j < c.count then 0 else 1) + faults ch v", "(if j < c.count then 0 else 0) + faults ch v"),
    ("document: labels of literals may be missing", BEGINS, "", BEGINS, "(t.labels ++ s.rest.reserved ++", "(s.rest.reserved ++"),
    ("document: a plan may name a `let`", BEGINS, "", BEGINS, "!r.op.structural && r.definition = i", "r.definition = i"),
    ("supposition: a run may begin with a ground", BEGINS, "", BEGINS, "t.orderly s = true ∧ t.grounds s = 0 ∧ ∃ o", "t.orderly s = true ∧ ∃ o"),
    ("supposition: a report says nothing of a ground", BEGINS, "", BEGINS, "C.last text s = some .report → t.grounds s ≠ 0", "C.last text s = some .report → t.grounds s = t.grounds s"),
    ("supposition: the last line isn't named", BEGINS, "", BEGINS, "    C.last text s = some .report ∨ C.last text s = some .projection\n  /-- `else", "    C.last text s = some .report ∨ C.last text s ≠ some .report\n  /-- `else"),
    ("supposition: a report never comes, which contradicts nothing said here but the machine", BEGINS, "", BEGINS, "some .report → t.grounds s ≠ 0\n", "some .report → False\n"),
    ("statement: the record for a start that is reported", BEGINS, "", BEGINS, "C.last text s = some .report ∨ C.last text s = some .projection ∧\n      ∃ o, s.offer", "C.last text s = some .projection ∧\n      ∃ o, s.offer"),
    ("digest: one constant of SHA-256", ANSWERS, "", DIGEST, "0x428a2f98", "0x428a2f99"),
    ("digest: the length of the message is left out", ANSWERS, "", DIGEST, "(8 * n) >>> (8 * i) % 256", "0 * (8 * n) >>> (8 * i) % 256"),
    ("record: the values of literals are left out", ANSWERS, "", DIGEST, "listed ((w.pool.filter fun x => labels.contains x.1).map", "listed ((w.pool.filter fun x => labels.contains x.1 && false).map"),
    ("record: the places of a prim's operands exchanged", ANSWERS, "", DIGEST, "| .prim o a b => some (listed [text' o, number (d.at a), number (d.at b)])", "| .prim o a b => some (listed [text' o, number (d.at b), number (d.at a)])"),
    ("carries: any digest passes", DIGEST, "", DIGEST, "| some t, some h => t.subject = h\n", "| some t, some h => t.subject = h || h = h\n"),
    ("belongs: the digest isn't asked for", DIGEST, "", DIGEST, "| some p => accepts text p && carries text w\n", "| some p => accepts text p\n"),
    ("text: another digest", ANSWERS, "", SHELF, '"6cd01a85', '"6cd01a86'),
    # These build. The last step must notice them: the kernel in the judge, or a fingerprint.
    ("list: it names no theorem any more", "last", r"the list names no theorem of Text", "checks/fingerprints.txt", None, "leanprover/lean4:v4.34.0\n"),
    ("theorem: an axiom more, in a new file", "last", r"the axiom LoomText4\.trick is none of Lean's three", "Text/Q.lean", None, "import Text.Right\naxiom LoomText4.trick : 1 = 2\n", *Q),
    ("theorem: a missing proof, with the warning turned off", "last", r"LoomText4\.no rests on the axiom sorryAx", "Text/Q.lean", None, "set_option warn.sorry false\ntheorem LoomText4.no : 1 = 2 := sorry\n", *Q),
    ("theorem: 1 = 2 by compiled code", "last", r"the axiom LoomText4\.lie\S* is none of Lean's three", "Text/Q.lean", None, """def LoomText4.yes : Bool := true
@[implemented_by LoomText4.yes] def LoomText4.not : Bool := false
theorem LoomText4.lie : LoomText4.not = true := by native_decide
theorem LoomText4.no : 1 = 2 := Bool.noConfusion (show false = true from LoomText4.lie)
""", *Q),
    ("theorem: 1 = 2 put in past the kernel", "last", r"LoomText4\.no: the kernel refuses it", "Text/Q.lean", None, """import Lean
set_option debug.skipKernelTC true in
run_cmd Lean.Elab.Command.liftCoreM <| Lean.addDecl (.thmDecl { name := `LoomText4.no, levelParams := [], type := Lean.mkConst ``False, value := Lean.mkConst ``True.intro })
""", *Q),
    ("theorem: 1 = 2 by a false note in a term, which the kernel believes and `leanchecker` passes", "last", r"a term with a hole", "Text/Q.lean", None, NOTE, *Q),
    ("supposition: one more, which the example machine satisfies and no proof uses", "last", r"moved or new: [^\n]*LoomText4\.text_right, [^\n]*LoomText4\.Shelf\.right", ASSUMED, MORE,
        "  r_more : ∀ {text o t}, M.Taken text o t → ∀ i s, M.pass (M.call text o (.clean i) s).1 = M.pass s\n" + MORE, MODEL, "  r_exit := by", "  r_more _ _ _ := rfl\n  r_exit := by"),
    ("statement: `foreign` for starts without a plan only", "last", r"moved or new: LoomText4\.foreign\n", DIGEST, "theorem foreign (text : String)", "theorem foreign (_text text : String)"),
    ("statement: a definition under it, the last line can be nothing else", "last", r"moved or new: [^\n]*LoomText4\.start_right, [^\n]*LoomText4\.belongs_right", BEGINS, '  | projection  -- "public-projection"\n  | other\n', '  | projection  -- "public-projection"\n'),
    ("text: another digest in a text whose digest isn't compared", "last", r"moved or new: LoomText4\.Zero\.accepted, LoomText4\.Zero\.right\n", ZERO, '"042aec0c', '"042aec0d'),
]


def fault(row):
    """Was it noticed where it is due, and what was said."""
    name, due, word, *edits = row
    with tempfile.TemporaryDirectory() as tmp:
        for e in ("E3", "E4"):
            (Path(tmp) / e).symlink_to(HERE.parent / e)
        copy = Path(tmp) / HERE.name
        shutil.copytree(HERE, copy, symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
        for file, old, new in zip(edits[::3], edits[1::3], edits[2::3]):
            text = "" if old is None else (copy / file).read_text(encoding="utf-8")
            if old is not None and text.count(old) != 1:
                return False, f"NOT PLANTED: {file} has the old words {text.count(old)} times"
            (copy / file).write_bytes((new if old is None else text.replace(old, new)).encode("utf-8"))
        if due == "last":
            said = io.StringIO()
            with contextlib.redirect_stdout(said):
                good = check(copy, look=False)
            said = said.getvalue()
            hit = re.search(word, said)
            return not good and "build: passed" in said and hit is not None, hit[0] if hit else said[-600:]
        for file in due.split("|"):
            args = ["lake", "env", "lean", AUDIT] if file == AUDIT else ["lake", "build", file[:-5].replace("/", ".")]
            if file == AUDIT and run(["lake", "build", "Texts", "LoomE4.Decode"], copy)[0]:
                return False, "stopped before the audit"
            code, out, _ = run(args, copy)
            hit = re.search(r"error: (\S+?\.lean):(\d+):\d+: (.*)", out) or re.search(r"(\S+?\.lean):(\d+):\d+: error[^:]*: (.*)", out)
            if code:
                return bool(hit) and hit[1].endswith(file) and word in out, hit[0] if hit else out[-300:]
        return False, "nothing stops"


def heavy(due):
    return due != "last" and bool({AUDIT, CALLED, TWICE, LATER, THREE, RULED} & set(due.split("|")))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    word = next((a[7:] for a in sys.argv if a.startswith("--only=")), "")
    rows = [f for f in FAULTS if re.search(word, f[0]) and ("--texts" in sys.argv or not heavy(f[1]))]
    good = 0
    for row in rows:
        if "--list" in sys.argv:
            print(row[0], "|", row[1])
            continue
        ok, said = fault(row)
        good += ok
        print(f"{'noticed' if ok else 'NOT AS DUE'}: {row[0]}\n    {' '.join(said.split())[:170 if ok else 700]}", flush=True)
    print(f"{good} of {len(rows)} noticed where they are due")
    return 0 if rows and good == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
