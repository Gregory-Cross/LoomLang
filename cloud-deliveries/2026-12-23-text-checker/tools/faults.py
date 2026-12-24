"""python3 faults.py [--run] : plants 76 faults in the C text of bank.py's program, one at a time. Each must be refused. With --run each wrong text is also
compiled and run at the 20 starts of bank.py under both observers (environment as in REPEAT.md): does a run show it, and how? If none does,
it is run with a cut at each event. Exit 1 if one is accepted."""
import collections, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1])]
import bank, lab, textcheck

S = lambda i, h="step": f"if(!a1_{h}(r,&f,{i})) goto stop;\n"
R = lambda c, bad="false": f"if(!a1_release(r,&f,{c},false)) return {bad};\n"
M = "M1_INVALID"
CALL = "{ cell pass[2]={frame[3],frame[4]};\nframe[3]=(cell){0};\nframe[4]=(cell){0};\nA1_GUARD(stack_call,fill();)\nif(!definition_1(r,&f,3,pass)) goto stop; }\n"
F = [  # (kind, what, old text, new text). The first place where the old text stands is changed
    ("wrong place", "a read takes the other parameter", '"f.s1",NULL,LOCAL,0,0,29,3,"f",NULL,0,1,', '"f.s1",NULL,LOCAL,0,0,29,3,"f",NULL,0,0,'),
    ("wrong place", "a read takes a let's cell, not the parameter's", '"d.p2",NULL,LOCAL,0,0,9,2,"d",NULL,0,0,', '"d.p2",NULL,LOCAL,0,0,9,2,"d",NULL,0,1,'),
    ("wrong place", "right cell, but said to be a parameter", '"d.a1",NULL,LOCAL,0,0,9,1,"d",NULL,0,1,6,NULL,NULL,17,', '"d.a1",NULL,LOCAL,0,0,9,1,"d",NULL,0,1,6,NULL,NULL,0,'),
    ("wrong place", "a result goes into a full cell", '"f.s2",NULL,LOCAL,0,0,26,1,"f",NULL,0,1,6,', '"f.s2",NULL,LOCAL,0,0,26,1,"f",NULL,0,1,5,'),
    ("wrong place", "a result goes into the cell of a variable", '"d.p3",NULL,LOCAL,0,0,8,2,"d",NULL,0,0,9,', '"d.p3",NULL,LOCAL,0,0,8,2,"d",NULL,0,0,1,'),
    ("wrong place", "the function returns another cell", S(10, "return"), S(1, "return")),
    ("wrong place", "the root moves another cell", S(17, "move"), S(0, "move")),
    ("wrong place", "a parameter is received from the other place", "if(!a1_receive(r,&f,0,pass+0)) return false;\nif(!a1_receive(r,&f,1,pass+1)) return false;\n", "if(!a1_receive(r,&f,0,pass+1)) return false;\nif(!a1_receive(r,&f,1,pass+0)) return false;\n"),
    ("wrong place", "an argument is copied from another cell", "{ cell pass[2]={frame[8],frame[9]};", "{ cell pass[2]={frame[8],frame[7]};"),
    ("wrong place", "the branch's variable stands elsewhere than its reads look", 'arms_39[]={{1,3,', 'arms_39[]={{1,4,'),
    ("exchanged", "two reads", S(1) + S(2), S(2) + S(1)),
    ("exchanged", "two operands in the table of children", "args_23[]={21,22}", "args_23[]={22,21}"),
    ("exchanged", "two arguments in the array", "={frame[3],frame[4]};", "={frame[4],frame[3]};"),
    ("exchanged", "the two fields of a primitive", S(14) + R(15, M) + S(15), S(15) + S(14) + R(15, M)),
    ("exchanged", "two whole arguments", S(21) + S(22) + S(23) + R(4) + R(3) + S(24) + S(25) + S(26) + R(7) + R(6), S(24) + S(25) + S(26) + R(7) + R(6) + S(21) + S(22) + S(23) + R(4) + R(3)),
    ("exchanged", "a read before the let is bound", S(17, "bind") + S(4), S(4) + S(17, "bind")),
    ("exchanged", "the set opens after the first argument", S(8, "open") + S(6), S(6) + S(8, "open")),
    ("exchanged", "the analysis starts after its subject", S(39, "enter") + S(32), S(32) + S(39, "enter")),
    ("too early", "an operand before its step", S(23) + R(4) + R(3), R(4) + S(23) + R(3)),
    ("too early", "the let's variable before its last read", S(5) + S(8, "open") + S(6), S(5) + S(8, "open") + R(1, M) + S(6)),
    ("too early", "a waiting operand, seen only by the lists of what waits", S(5) + S(8, "open"), S(5) + R(6, M) + S(8, "open")),
    ("too early", "a parameter before the result has left", S(9, "return") + R(1), R(1) + S(9, "return")),
    ("too early", "the branch's variable before the difference", S(36) + S(37) + R(9) + R(8) + R(3), S(36) + R(3) + S(37) + R(9) + R(8)),
    ("too late", "an operand after the next step", S(12) + R(13, M) + R(12, M) + S(13), S(12) + S(13) + R(13, M) + R(12, M)),
    ("too late", "the let's variable after the result has moved", R(1, M) + S(17, "move"), S(17, "move") + R(1, M)),
    ("too late", "never: an operand", R(16, M), ""),
    ("too late", "never: a parameter", S(10, "return") + R(1) + R(0), S(10, "return") + R(1)),
    ("too late", "never: a parameter at the jump", R(2) + R(1) + R(0) + S(27, "jump"), R(2) + R(1) + S(27, "jump")),
    ("too late", "never: the last value of the run", "if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;\n", ""),
    ("twice", "an operand", R(15, M), R(15, M) * 2),
    ("twice", "a let's variable", R(2, M) + R(1, M), R(2, M) + R(1, M) * 2),
    ("twice", "a step: paid two times", S(5), S(5) * 2),
    ("twice", "an operand let go as if a stop had come", R(15, M), R(15, M) + "if(!a1_release(r,&f,15,true)) return M1_INVALID;\n"),
    ("wrong price", "a sum said to be a difference", '"f.more",NULL,ADD', '"f.more",NULL,SUB'),
    ("wrong price", "a get said to be a compare", '"d.ge",NULL,GET', '"d.ge",NULL,COMPARE'),
    ("wrong price", "a tuple with one field less", 'args_9[]={4,5,8}', 'args_9[]={4,5}'),
    ("wrong price", "the arity of the tuple", '"d.t",NULL,TUPLE,0,0,16,1,"d",NULL,3', '"d.t",NULL,TUPLE,0,0,16,1,"d",NULL,2'),
    ("wrong price", "a case said to be a tuple", '"g.q",NULL,CASE,0,0,40,1,"g",NULL,1,0,5,args_31,NULL,0,3,1,', '"g.q",NULL,TUPLE,0,0,40,1,"g",NULL,1,0,5,args_31,NULL,0,0,0,'),
    ("wrong price", "a step left out: not paid at all", S(11), ""),
    ("after the act", "a call is paid when it is over", S(3) + CALL, CALL + S(3)),
    ("after the act", "a call of itself is paid after the jump's releases", S(27, "tail") + R(2) + R(1) + R(0), R(2) + R(1) + R(0) + S(27, "tail")),
    ("after the act", "the entry is paid after the first read", S(0) + S(3, "open") + S(1), S(3, "open") + S(1) + S(0)),
    ("branch", "the two paths change places", "if(b==0) {\n" + S(33), "if(b==1) {\n" + S(33)),
    ("branch", "the else gets the number of the way without a path", "} else if(b==1) {\n" + S(38), "} else if(b==2) {\n" + S(38)),
    ("branch", "the else runs always", "} else if(b==1) {\n" + S(28), "} else {\n" + S(28)),
    ("branch", "the bodies of two paths change places", "args_29[]={20,27,28}", "args_29[]={20,28,27}"),
    ("branch", "the branch asks for another number", "arms_29[]={{2,2,", "arms_29[]={{1,2,"),
    ("branch", "the analysis asks for another choice", '"g.an",NULL,ANALYSIS,0,0,40,2,"g",NULL,3,0,10,args_39,NULL,0,3,1,', '"g.an",NULL,ANALYSIS,0,0,40,2,"g",NULL,3,0,10,args_39,NULL,0,2,1,'),
    ("constant", "another literal", '"d.ix","two"', '"d.ix","one"'),
    ("constant", "a case with another number", '"g.q",NULL,CASE,0,0,40,1,"g",NULL,1,0,5,args_31,NULL,0,3,1,', '"g.q",NULL,CASE,0,0,40,1,"g",NULL,1,0,5,args_31,NULL,0,3,0,'),
    ("constant", "the count of a declared choice", 'choices[]={{"option","2"},{"order","3"},{"truth","2"},{"a","2"}', 'choices[]={{"option","2"},{"order","3"},{"truth","2"},{"a","3"}'),
    ("constant", "the order of the literals", "written[]={2,11,19,22,0}", "written[]={11,2,19,22,0}"),
    ("constant", "a name in the record", '{"su","g.su"', '{"su","g.us"'),
    ("constant", "the digest of the program", '"18c97f74', '"18c97f75'),
    ("wrong definition", "the function of another definition", "if(!definition_1(r,&f,3,pass))", "if(!definition_2(r,&f,3,pass))"),
    ("wrong definition", "the name of another definition", '"d.cf",NULL,CALL,0,0,17,1,"d","f"', '"d.cf",NULL,CALL,0,0,17,1,"d","g"'),
    ("wrong definition", "the parameters of another definition", '"d","f",2,0,5,args_3,formals_1', '"d","f",2,0,5,args_3,formals_2'),
    ("wrong definition", "a call under the number of another call", "if(!definition_2(r,&f,8,pass))", "if(!definition_2(r,&f,3,pass))"),
    ("no check", "a step", S(7), "a1_step(r,&f,7);\n"),
    ("no check", "a call", "if(!definition_2(r,&f,8,pass)) goto stop; }", "definition_2(r,&f,8,pass); }"),
    ("no check", "a select", "b=a1_select(r,&f,39); if(b<0) goto stop;", "b=a1_select(r,&f,39);"),
    ("no check", "a step that goes on", S(24), "if(!a1_step(r,&f,24)) goto body;\n"),
    ("no check", "a stop writes no last line", "return a1_project(r)?M1_DONE:M1_INCOMPLETE;", "return M1_DONE;"),
    ("no check", "a stop leaves a cell", "for(size_t i=18;i-->0;)", "for(size_t i=17;i-->0;)"),
    ("no check", "a stop returns yes", "a1_abandon(r,&f);\nreturn false;\n}\nstatic __attribute__((noinline)) m1_status root", "a1_abandon(r,&f);\nreturn true;\n}\nstatic __attribute__((noinline)) m1_status root"),
    ("loop", "a call of itself takes a frame", S(27, "tail") + R(2) + R(1) + R(0) + S(27, "jump") + "goto body;\n",
     S(27) + "{ cell pass[3]={frame[5],frame[8],{NULL,0,0}};\nframe[5]=pass[2];\nframe[8]=pass[2];\nA1_GUARD(stack_call,fill();)\nif(!definition_1(r,&f,27,pass)) goto stop; }\n" + R(2)),
    ("loop", "the jump goes to the second line of the body", "body:\n" + S(29, "enter"), S(29, "enter") + "body:\n"),
    ("loop", "a step with the level's test in place of the call in last place", S(27, "tail"), S(27)),
    ("table", "one ticket too few", None, None), ("table", "one place too few for arguments (1)", "loom_a1_positions[4]", "loom_a1_positions[1]"),
    ("table", "the copies of an operand are two sites", ",33,33,", ",33,34,"),
    ("table", "a frame that is one cell too small", "cell frame[11]", "cell frame[10]"),
    ("found by the attacker", "a declared function without a body, and none declared for one", "definition_3(run *,", "definition_4(run *,"),
    ("found by the attacker", "a cell that is defined twice", "cell loom_a1_projection={0};\n", "cell loom_a1_projection={0};\n" * 2),
    ("found by the attacker", "a string that doesn't end", '"full destination root"', '"full destination root\\"'),
    ("found by the attacker", "a definition without a body", None, "no body"),
]


def planted():
    raw = lab.raw(bank.start()); good = lab.text(raw).decode()
    assert textcheck.check(raw, good.encode()) == ("ACCEPT", "")
    need = next(n for n in range(1, 99) if textcheck.check(raw, good.replace("tickets[30]", f"tickets[{n}]").replace(",30,loom_a1_t", f",{n},loom_a1_t").encode())[0] == "ACCEPT")
    for kind, what, old, new in F:
        if new == "no body": i = good.index("static __attribute__((noinline,unused)) bool definition_3("); text = (good[:i] + good[good.index("\n}\n", i) + 3:]).replace("static bool definition_3(run *,activation *,size_t,cell *);\n", "")
        elif old is None: text = good.replace("tickets[30]", f"tickets[{need - 1}]").replace(",30,loom_a1_t", f",{need - 1},loom_a1_t"); what += f" ({need - 1})"
        elif "positions" in old: text = good.replace(old, new).replace(",2,4,written", ",2,1,written")
        else: text = good.replace(old, new, 1)
        assert text != good, what
        yield kind, what, raw, text.encode()


def seen(job):
    """What do runs show? The first difference in this order: record, fault or refusal, count of what is held."""
    if job is None: return "-"
    out = collections.Counter()
    for s in bank.starts():
        for k, v in lab.judge(lab.raw(s), job).items(): out["doesn't compile" if k == "compiler" else v] += 1
    if not set(out) - {"equal"}:                        # then a cut at each single event of the run
        for w in bank.cuts(lab): out[lab.judge(lab.raw(bank.start(W=w)), job, ("ordinary",))["ordinary"] + " at a cut"] += 1
        out.pop("equal at a cut", 0)
    out.pop("equal", 0)
    return ", ".join(f"{v} {n}" for v, n in out.most_common()) or "NO RUN SHOWS IT"


if __name__ == "__main__":
    rows = list(planted()); verdicts = [textcheck.check(raw, t) for _, _, raw, t in rows]
    with ProcessPoolExecutor(3) as pool: runs = list(pool.map(seen, [t for *_, t in rows])) if "--run" in sys.argv else ["not run"] * len(rows)
    for (kind, what, _, _), (v, why), ran in zip(rows, verdicts, runs): print(f"{v:7} {kind}: {what} | {why[:110]} | runs of 40: {ran}")
    print(len(rows), "faults,", sum(v == "REFUSE" for v, _ in verdicts), "refused,", sum("NO RUN" not in x for x in runs) if "--run" in sys.argv else "-", "seen by a run")
    sys.exit(any(v != "REFUSE" for v, _ in verdicts))
