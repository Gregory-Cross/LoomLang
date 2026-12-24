"""Self calls that end a branch (S3 B09, B10) under a3b-pair: they keep their frame, and every other call takes one.
python -B a1_jumps.py NEW_FOLDER [--starts | --twins] [--only TEXT] [--part K/N]     hold the build and run slots and the memory cap

a1_jumps.json was made before the code: starts with the SHA-256 of the stream for each observer, and the frames and jumps that the edition gives.
`whole` has the evaluator's stream where an image stops earlier, because the run needs a 65th frame. `wrong_frames` is what a rule for whole definitions
would give, once if every self call jumped and once if none of a definition with an ordinary one did.
The records do not say what jumped. So the twins are images that count their frames, jumps and blocks, and texts of the compiler with a jump where a call
belongs, or the other way round, which the check of the image must refuse at every level of optimisation."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_analysis
import a1_bundle
import a1_emit
import a1_form
import a1_offer
import arms
import calls
package = sys.modules.pop("machine", None)  # a1_compare.py reads m2's folder of this name, check_image.py milestone 1's module
import check_image as CI
if package:
    sys.modules["machine"] = package
from a1_analysis import ENTER, FAILED, FAULT, FREED, HEADER, PROGRAM, SELECT, unsent
import a1_case
from a1_case import HEAD, L1, NOTHING, OTHER, RUNTIME, SAME, STOP, STORAGE, TRANSPORT, U7

ROWS = json.loads((HERE / "a1_jumps.json").read_bytes())
STARTS = {}
for row in ROWS:  # a start that ends another one earlier names that one and its own grant
    STARTS[row["name"]] = row["start"] if "start" in row else dict(STARTS[row["of"]], grant=row["grant"], start=row["name"])
TABLE = dict(own=[dict(name=r["name"], start=STARTS[r["name"]], streams=r["streams"], alone=r["jumps"] > 1000) for r in ROWS], replay={},
             files={n: a1_analysis.TABLE["files"][n] for n in ("derived/T2", "derived/T4")})  # some twins need them

gone = lambda *cells: "".join("if(!a1_release(r,&f,%d,false)) return false;\n" % i for i in cells)
step = lambda site, helper="step": "if(!a1_%s(r,&f,%d)) goto stop;\n" % (helper, site)
unheard = lambda text: text.replace("goto stop", "f.level=0").replace("return false", "f.level=0")  # a no is read, and changes nothing
# In last-owner the last argument, site 20, reads the binder of a let, cell 4. That one took it from the branch's variable, cell 3. The branch of
# another choice has its variable there too, so a message calls this cell f.cell.3.
LAST = step(20) + step(21, "tail") + gone(4, 3, 2, 1, 0) + step(21, "jump")
NEXT = (ENTER, 2)
# In M2-1 four arguments go around: site 19, whose arguments are the sites 15 to 18.
CHECKS = "    const argument_set *a=find_set(r,f,i);\n"
SECOND = "    cell *second=argument(r,f,s,1); ticket *its=r->im->tickets+second->index; (void)its;\n"
# At a refused jump: is the first argument still where it was, and has the frame kept its number?
KEPT = (PROGRAM, step(19, "jump"), "if(!a1_jump(r,&f,19)) { fprintf(stderr,\"%d %d\\n\",!f.cells[0].box,f.number!=r->activation); goto stop; }\n")
EACH = "    for (size_t j=0;j<s->arity;++j) {\n        const ticket *t=owner("
LATE = [(RUNTIME, EACH, EACH.replace("j<s->arity", "j<1")), (RUNTIME, "#endif\n        *to=*from;\n", "#endif\n        if (!owner(r,f,from,0,\"jump\")) return false;\n        *to=*from;\n")]
AFTER = (ENTER, 1)


def broken(change, why, *more, first=1, number=1):
    return [(RUNTIME, CHECKS, SECOND + "    " + change + "\n" + CHECKS), KEPT, *more], "M2-1", AFTER, 2, "%d %d\n" % (first, number) + FAULT(why), HEAD, None


# In the edition's T4 the entry jumps out of its arm: cell 2 is the arm's variable, cell 1 a let's binder, cell 0 the parameter.
lost = lambda *cells: gone(*cells).replace("return false", "return M1_INVALID")
AGAIN, FOUR, TWO = lost(2, 1, 0) + step(4, "jump"), "derived/T4", "derived/T2"
CALLED = lambda edits: [(f, old, new.replace("!r->im->nodes[e->i].parent", "r->im->nodes[e->i].op==CALL").replace("!s->parent", "s->op==CALL")) for f, old, new in edits] + [
    (RUNTIME, "                  primitive?2:!i?3:", "                  primitive || s->op==CALL?2:!i?3:")]  # the hook sorts a call's line under another number
LEAK = [(PROGRAM, lost(1, 0) + step(4, "jump"), "f.cells[1]=(cell){0};\n" + lost(0) + step(4, "jump"))]
WHOLE = "    return (int)k;\n"  # a selection that leaves its subject where it was
FIND = "size_t k=in->position-2; /* the subject has position 1 and is no arm: then k is past every arm */"
NEXTREAD, SECONDREAD = ("literal", 7), ("local", 9)


# name, edits, start, the line it is about, exit, stderr, what is printed, what the live record must say (None: an exit that is not 0)
TWINS = [
    ("a binder goes before the last argument has read it", [(PROGRAM, LAST, gone(4) + LAST.replace(gone(4), ""))], "last-owner", ("local", 5), 2, FAULT("empty read source f.n9"), HEAD, None),
    ("an old argument goes before the new ones are safe", [(PROGRAM, step(15) + step(16), gone(0) + step(15) + step(16))], "last-owner", ("local", 3), 2, FAULT("empty read source f.d"), HEAD, None),
    ("a binder goes twice", [(PROGRAM, LAST, LAST.replace(gone(4), gone(4, 4)))], "last-owner", NEXT, 2, FAULT("empty f.n9"), HEAD, None),
    ("a branch's variable goes twice", [(PROGRAM, LAST, LAST.replace(gone(3), gone(3, 3)))], "last-owner", NEXT, 2, FAULT("empty f.cell.3"), HEAD, None),
    ("an old argument goes twice", [(PROGRAM, LAST, LAST.replace(gone(1), gone(1, 1)))], "last-owner", NEXT, 2, FAULT("empty f.t"), HEAD, None),
    ("a binder never goes", [(PROGRAM, LAST, LAST.replace(gone(4), ""))], "last-owner", ("let-extension", 1), 2, FAULT("full destination f.n9"), HEAD, None),
    ("a branch's variable never goes", [(PROGRAM, LAST, LAST.replace(gone(3), ""))], "last-owner", (SELECT, 3), 2, FAULT("full destination f.cell.3"), HEAD, None),
    ("an old argument never goes", [(PROGRAM, LAST, LAST.replace(gone(2), ""))], "last-owner", NEXT, 2, FAULT("jump full destination f.u frame 2 source 18"), HEAD, None),
    ("two arguments change places in the image's table", [(PROGRAM, "args_21[]={17,19,20};", "args_21[]={17,20,19};")], "last-owner", ("entry", 0), 2, "m1 child: Admission shape\n", NOTHING, None),
    ("two arguments change places before the call", [(PROGRAM, LAST, LAST.replace(step(20), step(20) + "{ cell x=frame[10]; frame[10]=frame[11]; frame[11]=x; }\n"))], "last-owner", ("call", 1), 2,
     FAULT("argument 2 holder pair"), HEAD, None),
    ("the arguments land in the wrong places", [(RUNTIME, "cell *from=argument(r,f,s,j),*to=f->cells+j;", "cell *from=argument(r,f,s,j),*to=f->cells+s->arity-1-j;")], "M2-1", AFTER, 0, "", OTHER, {}),
    ("the frame keeps its old number", [(RUNTIME, "    f->number=r->activation;\n    f->bound=r->prefix;\n", "    f->bound=r->prefix;\n")], "M2-1", AFTER, 2,
     FAULT("holder activation f.d frame 2 ticket 3"), OTHER, None),
    # The second argument is bad: no argument has moved. The same with the checks in the loop of the moves, as they were.
    ("the second argument has another generation", *broken("second->gen^=1;", "ticket generation")),
    ("the second argument has another holder", *broken("its->holder=f->cells;", "holder pair")),
    ("the second argument is another commit's", *broken("++its->ordinal;", "argument 2 producer")),
    ("the second argument was given to no call", *broken("its->assigned=false;", "argument 2 producer")),
    ("the place of the second argument is full", *broken("f->cells[1]=*argument(r,f,s,2);", "jump full destination f.a frame 2 source 13")),
    ("the last argument has another generation", *broken("(argument(r,f,s,3))->gen^=1;", "ticket generation")),
    ("a check after the first move", *broken("second->gen^=1;", "ticket generation", *LATE, first=0)),
    ("the second argument's ticket has the number of another frame", *broken("--its->activation;", "holder pair")),
    ("two arguments hold one ticket", *broken("*second=*argument(r,f,s,0);", "holder pair")),
    ("the frame takes its new number before the checks", *broken("f->number=r->activation;", "argument set closed", number=0)),
    ("the jump repeats the entry", [(PROGRAM, "if(!a1_receive(r,&f,0,pass+0)) return false;\n", "again:\nif(!a1_receive(r,&f,0,pass+0)) return false;\n"),
                                    (PROGRAM, step(19, "jump") + "goto body;\n", step(19, "jump") + "if(f.number) goto again;\ngoto body;\n")], "M2-1", AFTER, 2, FAULT("full destination f.d"), HEAD, None),
    # What stays behind in a cell that another owner uses next. In three-ways the second branch jumps, and the first one ends the run.
    ("the subject stays, and an operand of a branch needs its cell", [(HEADER, FREED, WHOLE)], "M2-1", ("sub", 0), 2, FAULT("full destination f.t3"), HEAD, None),
    ("the second branch leaves its variable, and the first one needs the cell", [(PROGRAM, step(12, "tail") + gone(2), step(12, "tail"))], "three-ways", (SELECT, -1), 2,
     FAULT("full destination f.cell.2"), HEAD, None),
    ("the second branch leaves an operand, and the subject needs the cell", [(PROGRAM, step(11) + gone(5, 4), step(11) + gone(5))], "three-ways", NEXTREAD, 2,
     FAULT("full destination f.t2 frame 5 ticket 4"), HEAD, None),
    ("a record finds the branch by its cell", [(HEADER, FIND, "size_t k=0; while (k<s->alternative && s->arms[k].cell!=p->binding) ++k; in=p;")], "three-ways", SECONDREAD, 0, "", OTHER, {}),
    # Faults that the review of N2's account asks for. Only a run with an open subject of the caller sees the second.
    ("the visits start again at the jump", [(RUNTIME, "    f->number=r->activation;\n    f->bound=r->prefix;\n",
                                             "    f->number=r->activation;\n    f->bound=r->prefix;\n    for (size_t v=0;v<r->im->count;v++) r->im->visits[v]=0;\n")], "M2-1", AFTER, 0, "", OTHER, {}),
    ("the jump also closes a subject", [(RUNTIME, "    f->number=r->activation;\n    f->bound=r->prefix;\n", "    f->number=r->activation;\n    f->bound=r->prefix;\n    if (r->open) --r->open;\n")],
     "subject", (SELECT, -1), 2, FAULT("open subject"), HEAD, None),
    ("a branch that jumps fills the join", [(PROGRAM, step(12, "tail"), "frame[7]=frame[0];\n" + step(12, "tail"))], "three-ways", ("local", 11), 2, FAULT("full destination f.t5 frame 5 ticket 0"), HEAD, None),
    # The edition's own documents
    ("T4: the arm's variable never goes", [(PROGRAM, AGAIN, AGAIN.replace(lost(2), ""))], FOUR, (SELECT, 1), 2, FAULT("full destination d.a.b0"), HEAD, None),
    ("T4: the arm's variable goes after the jump", [(PROGRAM, AGAIN, AGAIN.replace(lost(2), "") + lost(2))], FOUR, ("local", 3), 2, FAULT("holder activation d.a.b0 frame 2 ticket 1"), HEAD, None),
    ("T4: the let's binder goes before the arm's variable", [(PROGRAM, AGAIN, lost(1, 2, 0) + step(4, "jump"))], FOUR, ("call", 0), 0, "", SAME, {}),  # no record tells
    ("T4: a cut in the arm leaves the variable", [(PROGRAM, "if(!a1_release(r,&f,i,true))", "if(i!=2 && !a1_release(r,&f,i,true))")], "K7b-4", None, 0, "", SAME, None),  # only the count of owners at the close tells
    ("T4: a selection isn't sent", [unsent(14)], FOUR, (SELECT, 0), 3, TRANSPORT, HEAD, FAILED),
    ("T4: no storage for the line of the let", [a1_case.SEEN, a1_case.UNSTORED], FOUR, L1, 3, "1 1 1\n" + STORAGE, HEAD, {}),
    ("T4: the line of the let isn't sent", [a1_case.SEEN, a1_case.UNSENT], FOUR, L1, 3, "1 1 1\n" + TRANSPORT, HEAD, FAILED),
    *(("T4: no storage for the %s line of the jump, %s growth" % (what, word), CALLED(a1_case.growth(kind, at, kind == 1)), FOUR, ("call", 0), code, err, output, {})
      for kind, what, code, err, output in ((1, "stop", 4, "m1 child: stop record storage\n", HEAD), (2, "paid", 0, U7 % ("d.again", 4), STOP)) for at, word in ((1, "first"), (2, "later"))),
    # Each turn leaves one ticket behind. The image has 8, and a turn needs 3 at the read in g: the 7th turn finds none.
    ("T2: the arm's variable is lost and its ticket stays", LEAK, TWO, ("local", 19), 2,
     FAULT("ticket table"), HEAD, None),
]

# Counters: the deepest frame, the jumps, how far apart the frames of the jumps were, the most blocks at one time and the values formed.
COUNTED = [
    (RUNTIME, "/* A fresh block is private and has no owner.", "static size_t seen_frames=1,seen_jumps,seen_live,seen_most; static size_t seen_low,seen_high;\n/* A fresh block is private and has no owner."),
    (RUNTIME, "    if (b) live_allocated();\n", "    if (b) { live_allocated(); if (++seen_live>seen_most) seen_most=seen_live; }\n"),
    (RUNTIME, "    live_freed();\n", "    live_freed(); --seen_live;\n"),
    (RUNTIME, "    t->activation=f->number;\n    return true;\n}\nbool a1_return(", "    t->activation=f->number;\n    if (f->level>seen_frames) seen_frames=f->level;\n    return true;\n}\nbool a1_return("),
    (RUNTIME, "    f->number=r->activation;\n    f->bound=r->prefix;\n", "    char spot; size_t here=(size_t)&spot; ++seen_jumps;\n    if (!seen_low || here<seen_low) seen_low=here;\n    if (here>seen_high) seen_high=here;\n"
                                                                         "    f->number=r->activation;\n    f->bound=r->prefix;\n"),
    (RUNTIME, "    A1_GUARD(quarantine_end,", "    fprintf(stderr,\"%zu %zu %zu %zu %zu\\n\",seen_frames,seen_jumps,seen_high-seen_low,seen_most,(size_t)r->formed);\n    A1_GUARD(quarantine_end,"),
]
LONG = ("DC-equal", "DC-65-full", "DC-3-v64", "T01-else-63", "T02-nested-let-63", "T03-root-64", "T11-handoff-63", "T12-duplicate-63")  # of Dot's programs
ONE_DEPTH = ("M1-64", "loop-120", "loop-5040", "only-jumps", *LONG, "long-loop", "loop-only-jumps", "loop-unary")  # every jump of these runs leaves from the same depth


def counted(build, chosen=None, starts=STARTS):
    """The frames and jumps of the runs are the edition's, and a longer loop needs no more blocks or stack. a1_rules.py has rows of its own."""
    def numbers(row):
        name = row["name"]
        code, text, err, _ = a1_offer.child(build("counted " + name, starts[name], "development", COUNTED), a1_emit.prepare(a1_offer.raw(starts[name]), "ordinary")[1])
        if code:
            return [code, err[-200:]]
        paid = sum(a1_form.formed(json.loads(line)) for line in a1_offer.split(text))
        return [*(int(x) for x in err.split()), paid, a1_form.misnamed(text)]
    chosen = chosen or [r for r in ROWS if not ("whole" in r or "of" in r) and (r["start"]["batch"] == "N3" or r["name"] in LONG)]
    with ThreadPoolExecutor(3) as pool:
        seen = dict(zip([r["name"] for r in chosen], pool.map(numbers, chosen)))
    for row in chosen:
        name, got = row["name"], seen[row["name"]]
        good = got[:2] == [row["frames"], row["jumps"]] and (name not in ONE_DEPTH or got[2] == 0) and got[4:] == [got[4], got[4], None]
        yield dict(case="counted: " + name, differ={} if good else dict(seen=got, want=[row["frames"], row["jumps"], 0]))
    if "loop-120" not in seen:
        return
    small, large = seen["loop-120"], seen["loop-5040"]
    yield dict(case="counted: 5,040 turns form more values than 120, and each has its number", differ={} if large[4] > 5040 > small[4] > 120 else dict(seen=[small, large]))
    yield dict(case="counted: 5,040 turns hold as many blocks as 120", differ={} if small[3] == large[3] and large[1] == 5040 else dict(seen=[small, large]), seen=[small, large])


def in_production(build):
    """Without the checks of a development image, a ticket that is lost at each jump still ends the run, at the first read that finds none free."""
    start = next(s for n, s, _ in a1_analysis.rows(TABLE, False) if n == TWO)
    wire = a1_emit.prepare(a1_offer.raw(start), "ordinary")[1]
    good = a1_offer.child(build("production T2", start, "production", []), wire)
    code, text, err, live = a1_offer.child(build("production T2 leak", start, "production", LEAK), wire)
    head = "".join(a1_offer.split(good[1], True)[:a1_case.place(good[1], ("local", 19))])
    fine = good[0] == 0 and (code, text, err) == (2, head, FAULT("ticket table"))
    yield dict(case="in production: T2: the arm's variable is lost and its ticket stays", differ={} if fine else dict(seen=[good[0], code, err[-300:], len(text), len(head)]))


def without_jumps(build):
    """A compiler that made every self call a call would stop these runs at the limit of frames."""
    kept, arms.tail_calls = (arms.tail_calls, calls.self_tail), lambda *_: frozenset()
    calls.self_tail = lambda *_: False  # the check of the plan looks for itself
    try:
        for name, fits in (("T01-else-2", True), ("T01-else-63", False), ("M1-64", False), ("deep-then-loop", False)):
            code, text, err, _ = a1_offer.child(build("no jump " + name, STARTS[name], "development", []), a1_emit.prepare(a1_offer.raw(STARTS[name]), "ordinary")[1])
            end = json.loads(a1_offer.split(text)[-1])["projection"] if text else {}
            yield dict(case="without jumps: " + name, differ={} if ("result" in end, end.get("stop", {}).get("cause")) == (fits, None if fits else "stack guard") else dict(seen=[code, err[-200:], end]))
    finally:
        arms.tail_calls, calls.self_tail = kept


# M1 has the site 6, a call that starts a let, and the site 10, which ends the branch.
CALL = "{ cell pass[2]={frame[2],{NULL,0,0}};\nframe[2]=pass[1];\nif(!definition_0(r,&f,6,pass)) goto stop; }\n"
CALL = CALL.replace("if(!def", "A1_GUARD(stack_call,fill();)\nif(!def")
TAIL, GONE, MOVE, BACK = step(10, "tail"), gone(1, 0), step(10, "jump"), "goto body;\n"
JUMP = TAIL + GONE + MOVE + BACK
ENTRY = "if(!a1_receive(r,&f,0,pass+0)) return false;\n"
WRONG = [
    ("a call where a jump is planned", [(JUMP, step(10) + CALL.replace(",6,", ",10,").replace("[2]", "[6]"))]),
    ("a jump where a call is planned", [(CALL, step(6, "tail") + step(6, "jump") + BACK)]),
    ("the two change places", [(CALL, step(6, "tail") + step(6, "jump") + BACK), (JUMP, step(10) + CALL.replace(",6,", ",10,").replace("[2]", "[6]"))]),
    ("the jump has the call's number", [(MOVE, step(6, "jump"))]),
    ("the call has the jump's number", [(CALL, CALL.replace("&f,6,", "&f,10,"))]),
    ("the jump has not paid", [(TAIL, "")]),
    ("the jump paid as a step", [(TAIL, step(10))]),
    ("a step after the payment", [(TAIL, TAIL + step(9))]),
    ("the jump repeats the entry", [(ENTRY, "again:\n" + ENTRY), (JUMP, JUMP.replace(BACK, "if(f.number) goto again;\ngoto body;\n"))]),
    ("the jump skips the first step", [("body:\n" + step(12, "enter"), "body:\n" + step(12, "enter") + "past:\n"), (JUMP, JUMP.replace(BACK, "goto past;\n"))]),
    ("no jump after the transfer", [(MOVE + BACK, MOVE)]),
    ("the jump goes when the transfer refuses", [(MOVE, MOVE.replace("(!a1", "(a1"))]),
    ("the transfer's answer is not read", [(MOVE, "a1_jump(r,&f,10);\n")]),
    ("back to the head without a transfer", [(MOVE, "")]),
    ("a refused payment jumps", [(TAIL, unheard(TAIL))]),
    ("a refused payment makes the call", [(step(6), unheard(step(6)))]),
    ("the function goes on after a refused call", [(CALL, unheard(CALL))]),
    ("it says yes after the payment of a call, on one of two ways", [(step(6), step(6) + "if(f.number&1) return true;\n")]),
    ("it says yes after a refused call", [(CALL, CALL.replace("goto stop", "return true"))]),
    ("a step repeats itself", [(step(9), "over:\n" + step(9) + "if(f.number&1) goto over;\n")]),
]
LEVELS = ("-O0", "-O1", "-Os", "-O2", "-O3")
RIGHT = ("M1-2", "nest", "three-ways", "only-jumps", "last-owner", "loop-120", "T11-handoff-2", "no-jump-as-field")


def texts(out, starts=STARTS, right=RIGHT, wrong=WRONG, base="M1-2", changed="definition_0"):
    """The check of the sites on what GCC makes of the printed function, right and wrong. The images are built without optimisation. The other levels
    show what a compiler could merge or split. There the check may refuse a right text, but it must never take a wrong one. A wrong text is that of
    `base` with an edit in the function `changed`."""
    gcc = a1_offer.TOOLS[0][0]

    def verdicts(name, start, edits, level):
        folder = out / ("texts" + level)
        raw = a1_offer.raw(starts[start])
        units, _ = a1_bundle.bundle(raw, "production", None, 0)
        text = units["program.c"].decode("utf-8")
        if edits:  # The root function has the same lines and stays as it is
            head = text.index(" bool %s(run *r," % changed)
            end = text.index("\nstatic ", head)
            parts, k = [text[:head], text[head:end], text[end:]], 1
            for old, new in edits:
                if parts[k].count(old) != 1:
                    raise SystemExit("%s: found %d times: %r" % (name, parts[k].count(old), old))
                parts[k] = parts[k].replace(old, new)
            if BACK not in parts[k]:
                parts[k] = parts[k].replace("body:\n", "")  # GCC refuses a label that nobody uses
            text = "".join(parts)
        for n, b in units.items():
            if n.endswith(".h"):
                (folder / n).write_bytes(b)
        (folder / "program.c").write_text(text, encoding="utf-8", newline="\n")
        flags = [level if f == "-O0" else f for f in a1_offer.FLAGS]
        if level not in flags:
            raise SystemExit("the flags have no -O0")
        made = subprocess.run([str(gcc), *flags, "-S", "program.c", "-o", "program.s"], cwd=folder, capture_output=True, text=True, timeout=120)
        if made.returncode:
            raise SystemExit("%s: %s" % (name, made.stderr[-1500:]))
        lines = [x.strip() for x in (folder / "program.s").read_text("utf-8").splitlines()]
        found = []
        for function, planned in a1_bundle.call_sites(raw).items():
            if function + ":" not in lines:  # GCC left it out, since nothing calls it any more. The check of an image refuses that by this name
                found.append([function, "function without its assembly", len(planned["jumps"]), 0])
                continue
            mine = lines[lines.index(function + ":") + 1:]
            mine = mine[:mine.index(".seh_endproc")]
            back = [k for k, x in enumerate(mine) if x.startswith("jmp") and x.split()[1] + ":" in mine[:k]]
            try:
                CI.checked_sites(function, CI.Body(mine, dict(symbol=function)), planned)
                found.append([function, "good", len(planned["jumps"]), len(back)])
            except CI.GateError as error:
                found.append([function, error.record["check"], len(planned["jumps"]), len(back)])
        return found

    def at(level):
        (out / ("texts" + level)).mkdir()
        rows = []
        for start in right:
            found = verdicts(start, start, [], level)
            good = all(f[1] == "good" for f in found)
            rows.append(dict(case="text, %s: %s" % (level, start), differ={} if good or level != "-O0" else dict(seen=found), seen=found))
        for name, edits in wrong:
            found = verdicts(name, base, edits, level)
            refused = [f[1] for f in found if f[0] == changed]
            others = [f for f in found if f[0] != changed and f[1] != "good"] if level == "-O0" else []
            rows.append(dict(case="text, %s: %s" % (level, name), differ=dict(seen="taken") if refused == ["good"] else dict(seen=others) if others else {}, seen=refused))
        return rows
    with ThreadPoolExecutor(3) as pool:
        return [row for rows in pool.map(at, LEVELS) for row in rows]


def after(build, out):
    return [*counted(build), *in_production(build), *without_jumps(build), *texts(out)]


if __name__ == "__main__":
    sys.exit(a1_analysis.main(TABLE, TWINS, __doc__, after))
