"""python3 -B checks/check.py            build without a warning, then the audit, then the kernel once more over the compiled files
python3 -B checks/check.py --faults   changes in copies, of a text, the reader, the layout, the statement and the suppositions: which file stops the build?\n--faults K/N: only each N-th of them, from the K-th

Works in this folder, needs Lean 4.34.0 in the path and ../E3 beside it. A fault counts only if it is noticed in the file that is due."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re, shutil, subprocess, sys, tempfile

HERE = Path(__file__).resolve().parents[1]
MODULES = "Chars CText Source Assumed Tree Right Model Real Choice".split()

def run(folder, *command):
    p = subprocess.run(command, cwd=folder, capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout + p.stderr

def whole(folder):
    """None, or the first stage that stops and its first error."""
    for stage, command in (("build", ["lake", "build", "Text", "LoomE3.Decode"]), ("audit", ["lake", "env", "lean", "checks/Audit.lean"])):
        code, out = run(folder, *command)
        if code or "warning" in out:
            wrong = re.search(r"(?:error|warning): (\S+?\.lean):(\d+):\d+: (.*)", out) or re.search(r"(\S+?\.lean):(\d+):\d+: (?:error|warning)[^:]*: (.*)", out)
            return (stage, *wrong.groups()) if wrong else (stage, "?", "0", out[-300:])
    return None

line = lambda i: f"if(!a1_step(r,&f,{i})) goto stop;\n"
TEXT, SHARED, READER, SOURCE, ASSUMED, RIGHT, MODEL, REAL, AUDIT = ("texts/whole.c.txt", "texts/shared.c.txt", "Text/CText.lean", "Text/Source.lean",
    "Text/Assumed.lean", "Text/Right.lean", "Text/Model.lean", "Text/Real.lean", "checks/Audit.lean")
ENTER = "if(!a1_enter(r,&f,6)) goto stop;\n"
LARGER, BRANCH, CHOICE = "texts/larger.c.txt", "texts/branch.c.txt", "Text/Choice.lean"
BIND, GONE = "if(!a1_bind(r,&f,14)) goto stop;\n", "if(!a1_release(r,&f,1,false)) return M1_INVALID;\n"
CASE = '{"c","main.c",NULL,CASE,0,0,13,3,"main",NULL,1,0,13,args_12,NULL,0,3,2,'
FAULTS = [  # what, file, old, new, the file that must notice, a word of its message, and perhaps a second change: file, old, new
    ("text: a macro on top", TEXT, '#include "a1.h"\n', '#include "a1.h"\n#define a1_move(r,f,i) (a1_step(r,f,1) && (a1_move)(r,f,1))\n', REAL, "decide"),
    ("text: the variable is filled after the body's first read", TEXT, BIND + line(4), line(4) + BIND, REAL, "decide"),
    ("text: the variable is emptied before the last event", TEXT, line(13), GONE + line(13), REAL, "decide"),
    ("text: another alternative of the choice", TEXT, CASE, CASE[:-2] + "1,", REAL, "decide"),
    ("text: a copy counts its own visits", SHARED, "first[]={0,1,2,2,", "first[]={0,1,2,3,", REAL, "decide"),
    ("text: the operands of `get` exchanged", TEXT, "args_8[]={6,7}", "args_8[]={7,6}", REAL, "decide"),
    ("reader: two columns exchanged", READER, "num r.parent, num r.position, quoted", "num r.position, num r.parent, quoted", REAL, "decide"),
    ("reader: every sign may stand in a name", READER, "s.all fun c => c.isAlphanum || c == '_' || c == '.' || c == ' ' || c == '-'", "s.all fun _ => true", AUDIT, "accepted with the name"),
    ("layout: the variable's cell one too high", SOURCE, "(.release (v + a.lets))]))", "(.release (v + a.lets + 1))]))", RIGHT, ""),
    ("statement: another program, one site with another name", REAL, '(.op "g" .get ((.cons (.op "t"', '(.op "g" .get ((.cons (.op "T"', REAL, "decide"),
    ("statement: the record of a run with one more work", ASSUMED, "o.schedule o.input o.allowance)) ∧\n    ((M.view", "o.schedule o.input ⟨o.allowance.W + 1, o.allowance.C⟩)) ∧\n    ((M.view", RIGHT, ""),
    ("supposition: a limit from the beginning, which contradicts the others", ASSUMED, "  r_exit : ", "  r_more : ∀ {text o t}, M.Taken text o t → (M.view (M.atRoot text o)).limit = true\n  r_exit : ", MODEL, "",
        MODEL, "  r_exit := by", "  r_more T := rfl\n  r_exit := by"),
    ("supposition: a step never meets a limit, which is false of every computer", ASSUMED, "  r_exit : ", "  r_more : ∀ {text o t}, M.Taken text o t → ∀ i s, (M.view (M.call text o (.step i) s).1).limit = (M.view s).limit\n  r_exit : ", MODEL, "",
        MODEL, "  r_exit := by", "  r_more T i s := by\n    show (modelCall w _ _ (.step i) s).1.limit = s.limit\n    unfold modelCall; repeat' split\n    all_goals rfl\n  r_exit := by"),
    ("choice, text: the arm has another alternative", LARGER, "arms_6[]={{0,", "arms_6[]={{1,", CHOICE, "decide"),
    ("choice, text: the two paths exchanged", LARGER, "if(b==0) {\n" + line(4), "if(b==0) {\n" + line(5), CHOICE, "decide",
        LARGER, "} else if(b==1) {\n" + line(5), "} else if(b==1) {\n" + line(4)),
    ("choice, text: an arm doesn't empty the cell of its variable", LARGER, "if(!a1_release(r,&f,1,false)) return M1_INVALID;\n} else", "} else", CHOICE, "decide"),
    ("choice, text: the subject isn't announced", BRANCH, ENTER, "", CHOICE, "decide"),
    ("choice, reader: `else if` without `else`", READER, 'c!"} else if(b=="', 'c!"} if(b=="', CHOICE, "decide"),
    ("choice, C's meaning: b = 0 leads to a later path", ASSUMED, "| .path 0 :: l => if b = 0 then l", "| .path 0 :: l => if b = 1 then l", RIGHT, ""),
    ("choice, layout: the paths begin behind the subject's temporaries", SOURCE, "| .caseOf _ e _ ps => max (e.temps + 1) ps.temps", "| .caseOf _ e _ ps => e.temps + 1 + ps.temps", CHOICE, "decide"),
    ("choice, layout: `case_of` passes in a3a-pair", SOURCE, "(t.profile = .a3b || p.body.subjects = 0)", "true", AUDIT, "a choice passes in a3a-pair"),
    ("reader: a number may be longer than C's", SOURCE, " && r.alternative < 2 ^ 63) &&", ") &&", AUDIT, "a number that C reads otherwise"),
    ("reader: the same in the array of the arms", SOURCE, "j < 2 ^ 63 && cell", "j < 2 ^ 99 && cell", AUDIT, "a number that C reads otherwise"),
    ("statement: also for starts that the language refuses", ASSUMED, "(p.program o.pool).enters o.schedule o.input = true → M.taken", "True → M.taken", RIGHT, ""),
    ("statement: exit 0 is enough, whatever the last line says", ASSUMED, "def Machine.Whole (M : Machine) (text : String) (o : Offer) : Prop := M.exit text o = 0 ∧ (M.view (M.run text o).1).guard = false",
        "def Machine.Whole (M : Machine) (text : String) (o : Offer) : Prop := M.exit text o = 0", RIGHT, ""),
    ("choice, supposition: `a1_select` gives the number of the next path", ASSUMED, "(M.select text o i s).2 = some y.path", "(M.select text o i s).2 = some (y.path + 1)", RIGHT, ""),
    ("choice, supposition: `a1_select` never meets a limit, which is false of every computer", ASSUMED, "  r_exit : ", "  r_more : ∀ {text o t}, M.Taken text o t → ∀ i s, (M.view (M.select text o i s).1).limit = (M.view s).limit\n  r_exit : ", MODEL, "",
        MODEL, "  r_exit := by", "  r_more T i s := by\n    show (modelSelect w _ i s).1.limit = s.limit\n    unfold modelSelect; repeat' split\n    all_goals rfl\n  r_exit := by"),
]

def fault(row):
    what, file, old, new, due, word, *also = row
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "E3").symlink_to(HERE.parent / "E3")
        copy = Path(tmp) / "E3-text"
        shutil.copytree(HERE, copy, symlinks=True)
        text = (copy / file).read_text(encoding="utf-8")
        assert text.count(old) == 1, (what, text.count(old))
        (copy / file).write_text(text.replace(old, new), encoding="utf-8")
        if also:
            text = (copy / also[0]).read_text(encoding="utf-8")
            assert text.count(also[1]) == 1, what
            (copy / also[0]).write_text(text.replace(*also[1:]), encoding="utf-8")
        got = whole(copy)
    noticed = got is not None and got[1].endswith(due) and word in got[3]
    return noticed, f"{'noticed' if noticed else 'NOT AS DUE'}: {what}\n    {got and f'{got[0]}, {got[1]} line {got[2]}: {got[3][:110]}'}"

def main():
    if "--faults" in sys.argv:
        with ThreadPoolExecutor(2) as pool:
            part = next((a.split("/") for a in sys.argv if a.count("/") == 1 and a[0].isdigit()), ("0", "1"))
            rows = list(pool.map(fault, FAULTS[int(part[0])::int(part[1])]))
        print("\n".join(r[1] for r in rows)); print(f"{sum(r[0] for r in rows)} of {len(rows)} noticed where they are due")
        return 0 if all(r[0] for r in rows) else 1
    wrong = whole(HERE)
    print(wrong or "build without a warning, audit passed")
    code, out = run(HERE, "lake", "env", "leanchecker", *("Text." + m for m in MODULES))
    print("leanchecker:", "passed" if not code else out[-500:])
    return 1 if wrong or code else 0

if __name__ == "__main__":
    sys.exit(main())
