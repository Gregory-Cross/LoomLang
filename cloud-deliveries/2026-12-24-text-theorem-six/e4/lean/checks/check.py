"""python3 -B checks/check.py            build without a warning, then the audit, then the kernel once more over the compiled files
python3 -B checks/check.py --faults   changes in copies, of a text, the reader, the layout, the statement and the suppositions: which file stops the build?\n--faults K/N: only each N-th of them, from the K-th; --only=WORDS: only those whose name has them. The kernel needs up to 6 GB for a file

Works in this folder, needs Lean 4.34.0 in the path and ../E4 and ../E3 beside it. A fault counts only if it is noticed in the file that is due."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re, shutil, subprocess, sys, tempfile

HERE = Path(__file__).resolve().parents[1]
MODULES = "Chars CText Source Assumed Tree Beside Rules Right Model Kernel Real Choice Called Twice Later Three Ruled Begins Digest Answers".split()

def run(folder, *command):
    p = subprocess.run(command, cwd=folder, capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout + p.stderr

def whole(folder, due=""):
    """None, or the first stage that stops and its first error. `due`: of a planted fault the files that must notice. If they are parts of the library, only they
    are built, with what they need; a fault that they let pass is then not as due."""
    parts = ["Text." + f[5:-5] for f in due.split("|") if f.startswith("Text/")]
    # The files with texts one after another: the kernel needs up to 6 GB for each.
    for stage, command in (*(("build", ["lake", "build", m]) for m in parts or ["Text." + m for m in MODULES]), ("build", ["lake", "build", *(parts or ["Text", "LoomE4.Decode"])]), ("audit", ["lake", "env", "lean", "checks/Audit.lean"])):
        code, out = run(folder, *command)
        if code or "warning" in out:
            wrong = re.search(r"(?:error|warning): (\S+?\.lean):(\d+):\d+: (.*)", out) or re.search(r"(\S+?\.lean):(\d+):\d+: (?:error|warning)[^:]*: (.*)", out)
            return (stage, *wrong.groups()) if wrong else (stage, "?", "0", out[-300:])
    return None

line = lambda i: f"if(!a1_step(r,&f,{i})) goto stop;\n"
READER, SOURCE, ASSUMED, BESIDE, RIGHT, MODEL, AUDIT = ("Text/CText.lean", "Text/Source.lean", "Text/Assumed.lean", "Text/Beside.lean", "Text/Right.lean", "Text/Model.lean", "checks/Audit.lean")
REAL, CALLED, TWICE, LATER, THREE = "Text/Real.lean", "Text/Called.lean", "Text/Twice.lean", "Text/Later.lean", "Text/Three.lean"
RULES, RULED, TWO, COUNT = "Text/Rules.lean", "Text/Ruled.lean", "texts/two.c.txt", "texts/count.c.txt"
ANY = "|".join((REAL, "Text/Choice.lean", CALLED, TWICE, LATER, THREE))
SUM, TURNS, SEVEN = "texts/sum.c.txt", "texts/turns.c.txt", "texts/seven.c.txt"
MORE = "  r_exit : "
FAULTS = [  # what, file, old, new, the file that must notice, a word of its message, and perhaps a second change: file, old, new
    ("text: edition 3 in the image", SUM, "written,3,0,4,", "written,3,0,3,", CALLED, "decide"),
    ("text: `shl` and `shr` exchanged", SEVEN, 'NULL,SHL,', 'NULL,SHR,', LATER, "decide"),
    ("text: the operands of `divmod` exchanged", SEVEN, "args_6[]={4,5}", "args_6[]={5,4}", LATER, "decide"),
    ("text, driver: two ways exchanged", TURNS, "if(call==18) { if(!definition_2(r,caller,18,pass))", "if(call==18) { if(!definition_1(r,caller,18,pass))", TWICE, "decide"),
    ("text, driver: a way is missing", TURNS, "else if(call==18) { if(!definition_2(r,caller,18,pass)) return false; }\n", "", TWICE, "decide"),
    ("text, driver: it isn't used", TURNS, "if(!group_1(r,&f,3,pass)) goto stop; }", "if(!definition_1(r,&f,3,pass)) goto stop; }", TWICE, "decide"),
    ("text, driver: its array is too small", TURNS, "(run *r,activation *caller,size_t call,cell *given) {\ncell pass[2];\na1_carry(r,call,given,pass,2);", "(run *r,activation *caller,size_t call,cell *given) {\ncell pass[1];\na1_carry(r,call,given,pass,1);", TWICE, "decide"),
    ("text, driver: it goes round once", TURNS, "} while((call=r->handed));", "} while(0);", TWICE, "decide"),
    ("text, hand: a parameter stays", TURNS, "if(!a1_release(r,&f,0,false)) return false;\nif(!a1_hand(r,&f,18,pass)) goto stop;", "if(!a1_hand(r,&f,18,pass)) goto stop;", TWICE, "decide"),
    ("text, hand: no return behind it", TURNS, "if(!a1_hand(r,&f,18,pass)) goto stop;\nreturn true;\n", "if(!a1_hand(r,&f,18,pass)) goto stop;\n", TWICE, "decide"),
    ("text, hand: another row", TURNS, "if(!a1_hand(r,&f,18,pass))", "if(!a1_hand(r,&f,32,pass))", TWICE, "decide"),
    ("reader: a driver prints another copy", READER, 'c!"a1_carry(r,call,given,pass," ++ num d.room', 'c!"a1_carry(r,call,given,pass," ++ num (d.room + 1)', TWICE + "|" + THREE, "decide"),
    ("reader: AND is read as `or`", SOURCE, "| .prim .band => .band | .prim .bor => .bor", "| .prim .band => .bor | .prim .bor => .band", BESIDE, ""),
    ("layout: `root` hands over too", SOURCE, "⟨f, a, [], !root⟩ n", "⟨f, a, [], true⟩ n", RIGHT, ""),
    ("layout: what is handed over keeps the variables", SOURCE, "    else if z.hands then\n      .orStop (.tail i) :: ((z.held ++ (List.range z.arity).reverse).map", "    else if z.hands then\n      .orStop (.tail i) :: (((List.range z.arity).reverse).map", BESIDE, ""),
    ("drivers: a way that is missing passes", SOURCE, "    (given.getD g []).all fun (j, h) => t.road d.number j = some h", "    (given.getD g []).all fun (j, h) => t.road d.number j = some h || j = j", RIGHT, ""),
    ("drivers: the first call isn't looked at", SOURCE, "  | some G => t.road G i = some g\n", "  | some G => t.road G i = some g || g = g\n", RIGHT, ""),
    ("drivers: the room isn't looked at", SOURCE, "| some r => r.arity ≤ d.room |", "| some r => r.arity ≤ r.arity + d.room |", AUDIT, "too little room"),
    ("drivers: two may have one number", SOURCE, "  (t.drivers.map (·.number)).Nodup &&\n", "  (t.drivers.map (·.number)).length = t.drivers.length &&\n", AUDIT, "two of one number"),
    ("C's meaning: a driver returns after one call", ASSUMED, "via = none ∨ st ≠ .done ∨ (M.view s').next = 0 →", "via = none ∨ st ≠ .done ∨ (M.view s').next ≠ 0 →", RIGHT, ""),
    ("C's meaning: the next definition has the frame of the last", ASSUMED, "M.view (M.follow text o s') = { M.view s' with cells := fun _ => none } ∧", "(M.view (M.follow text o s')).said = (M.view s').said ∧", RIGHT, ""),
    ("statement: the record of a run with one more work", ASSUMED, "o.schedule o.input o.allowance)) ∧\n    ((M.view", "o.schedule o.input ⟨o.allowance.W + 1, o.allowance.C⟩)) ∧\n    ((M.view", RIGHT, ""),
    ("statement: also for starts that the language refuses", ASSUMED, "(p.program o.pool).enters o.schedule o.input = true → M.taken", "True → M.taken", RIGHT, ""),
    ("supposition: exit 0 also at the limit of nested calls, as in edition 3", ASSUMED, "(M.run text o).2 = .done ∧ (M.view (M.run text o).1).limit = false\n", "(M.run text o).2 = .done\n", RIGHT, ""),
    ("supposition: `a1_hand` leaves the row unsaid", ASSUMED, "with cells := fun _ => none, next := i })", "with cells := fun _ => none })", BESIDE, ""),
    ("supposition: the first argument doesn't take the call", ASSUMED, ", next := if j = 0 then 0 else (M.view s).next }", " }", RIGHT, ""),
    ("rules, text: a pattern asks for one tag less", TWO, '{tags_8+0,2,2,"f.r0.p"}', '{tags_8+0,1,2,"f.r0.p"}', RULED, "decide"),
    ("rules, text: two bodies exchanged", TWO, "args_8[]={6,7}", "args_8[]={7,6}", RULED, "decide"),
    ("rules, text: a variable of the head stays full", TWO, "if(!a1_release(r,&f,4,false)) return false;\nif(!a1_release(r,&f,3,false)) return false;\n", "if(!a1_release(r,&f,4,false)) return false;\n", RULED, "decide"),
    ("rules, text: the search asks another definition's heads", COUNT, "b=a1_match(r,&f,12);", "b=a1_match(r,&f,14);", RULED, "decide"),
    ("rules, text: a jump goes behind the search", COUNT, "body:\nb=a1_match(r,&f,12); if(b<0) goto stop;\n", "b=a1_match(r,&f,12); if(b<0) goto stop;\nbody:\n", RULED, "decide"),
    ("rules, text: a body reads the other variable", TWO, 'LOCAL,0,0,8,2,"f",NULL,0,3,6', 'LOCAL,0,0,8,2,"f",NULL,0,2,6', RULED, "decide"),
    ("rules, reader: the tags of a place are counted from the first", READER, "placeRows k ps (off + p.tags.length)", "placeRows k ps off", RULED, "decide"),
    ("rules, layout: a jump empties the head's variables in another order", SOURCE, "held := r.cells z.arity }", "held := (r.cells z.arity).reverse }", RULES, ""),
    ("rules, layout: a definition that may not match passes", SOURCE, "rs.any Ruling.free && rs.all fun r =>", "rs.all fun r =>", RULES, ""),
    ("rules, layout: the variables lie on the parameters", SOURCE, "placesOf ch d k a r.head)]", "placesOf ch d k (a - a) r.head)]", RULES, ""),
    ("rules, C's meaning: a constructor without a payload takes any", ASSUMED, "  | some (.tuple []), none => some []", "  | some _, none => some []", RULES, ""),
    ("rules, C's meaning: the last head that fits", ASSUMED, "    | some l => some (k, l)\n    | none => t.firstHead cells hs (k + 1)", "    | some l => some ((t.firstHead cells hs (k + 1)).getD (k, l))\n    | none => t.firstHead cells hs (k + 1)", RULES, ""),
    ("rules, supposition: `a1_match` gives the number of the next body", ASSUMED, "((M.matching text o i s).2 = some k ∧", "((M.matching text o i s).2 = some (k + 1) ∧", RULES, ""),
    ("rules, supposition: the variables stay empty", ASSUMED, "with cells := fill (M.view s).cells (xs.map (·.1)) (xs.map (·.2)) })", "with cells := (M.view s).cells })", RULES, ""),
    ("rules, supposition: `a1_match` never meets a limit, which is more than is needed", ASSUMED, MORE, "  r_more : ∀ {text o t}, M.Taken text o t → ∀ i s, (M.view (M.matching text o i s).1).limit = (M.view s).limit\n" + MORE, MODEL, "",
        MODEL, "  r_exit := by", "  r_more T i s := by\n    show (modelMatching w _ i s.m).1.limit = s.m.limit\n    unfold modelMatching; repeat' split\n    all_goals rfl\n  r_exit := by"),
    ("supposition: `a1_hand` never meets a limit, which is more than is needed", ASSUMED, MORE, "  r_more : ∀ {text o t}, M.Taken text o t → ∀ i s, (M.view (M.call text o (.hand i) s).1).limit = (M.view s).limit\n" + MORE, MODEL, "",
        MODEL, "  r_exit := by", "  r_more T i s := by\n    show (modelCall w _ _ (.hand i) s).1.limit = s.m.limit\n    unfold modelCall; repeat' split\n    all_goals rfl\n  r_exit := by"),
    ("supposition: a limit from the beginning, which contradicts the others", ASSUMED, MORE, "  r_more : ∀ {text o t}, M.Taken text o t → (M.view (M.atRoot text o)).limit = true\n" + MORE, MODEL, "",
        MODEL, "  r_exit := by", "  r_more T := rfl\n  r_exit := by"),
]

def fault(row):
    what, file, old, new, due, word, *also = row
    with tempfile.TemporaryDirectory() as tmp:
        for e in ("E3", "E4"):
            (Path(tmp) / e).symlink_to(HERE.parent / e)
        copy = Path(tmp) / "E4-text"
        shutil.copytree(HERE, copy, symlinks=True)
        text = (copy / file).read_text(encoding="utf-8")
        assert text.count(old) == 1, (what, text.count(old))
        (copy / file).write_text(text.replace(old, new), encoding="utf-8")
        if also:
            text = (copy / also[0]).read_text(encoding="utf-8")
            assert text.count(also[1]) == 1, what
            (copy / also[0]).write_text(text.replace(*also[1:]), encoding="utf-8")
        got = whole(copy, due)
    noticed = got is not None and got[1].endswith(tuple(due.split("|"))) and word in got[3]
    return noticed, f"{'noticed' if noticed else 'NOT AS DUE'}: {what}\n    {got and f'{got[0]}, {got[1]} line {got[2]}: {got[3][:110]}'}"

def main():
    if "--faults" in sys.argv:
        with ThreadPoolExecutor(1) as pool:
            part = next((a.split("/") for a in sys.argv if a.count("/") == 1 and a[0].isdigit()), ("0", "1"))
            word = next((a[7:] for a in sys.argv if a.startswith("--only=")), "")
            rows = list(pool.map(fault, [f for f in FAULTS[int(part[0])::int(part[1])] if re.search(word, f[0])]))
        print("\n".join(r[1] for r in rows)); print(f"{sum(r[0] for r in rows)} of {len(rows)} noticed where they are due")
        return 0 if all(r[0] for r in rows) else 1
    wrong = whole(HERE)
    print(wrong or "build without a warning, audit passed")
    code, out = run(HERE, "lake", "env", "leanchecker", *("Text." + m for m in MODULES))
    print("leanchecker:", "passed" if not code else out[-500:])
    return 1 if wrong or code else 0

if __name__ == "__main__":
    sys.exit(main())
