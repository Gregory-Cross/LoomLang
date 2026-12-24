"""Calls of another definition in last place under a4-pair: such a call is handed over, so it needs no frame of its own.
python -B a1_hand.py NEW_FOLDER [--starts | --twins] [--only TEXT] [--part K/N]     hold the build and run slots and the memory cap

a1_hand.json has the starts with the SHA-256 of the evaluator's stream for each observer. `frames` is the deepest frame and `jumps` the number of self
jumps, both counted from the evaluator's record and the document alone; `frames_before` is what a frame for each such call would need. `cut` starts have
the grant of a payment around the first two of these calls, or one less. The records do not say what was handed over. So images that count
their frames are among the rows, and the twins are faults planted in the program's text and in the runtime. The wrong texts at the end must be
refused by the check of the image, at every level of optimisation."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_analysis
import a1_jumps
from a1_analysis import FAULT, PROGRAM
from a1_case import HEAD, OTHER, RUNTIME, SAME
from a1_jumps import gone, step, unheard

ROWS = json.loads((HERE / "a1_hand.json").read_bytes())
STARTS = {row["name"]: row["start"] for row in ROWS}
TABLE = dict(own=[dict(name=r["name"], start=r["start"], streams=r["streams"]) for r in ROWS], replay={}, files={})
RECORDS = "m1_records.c"

# In pass-on, f is definition 1 and g is definition 2. f hands over at site 17: cell 3 is the let's binder, which site 12 reads for the first argument.
# g hands over at site 23. The run has three turns.
hand = lambda site: "if(!a1_hand(r,&f,%d,pass)) goto stop;\nreturn true;\n" % site
END = step(17, "tail") + gone(3, 2, 1, 0) + hand(17)
NEXT = ("local", 7)  # the first read of g
OPENING = "bool definition_2(run *r,activation *caller,size_t call,cell *pass) {\ncell frame[6]={0};\nactivation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,"
WAY1, WAY2 = "if(call==17) { if(!definition_2(r,caller,17,pass)) return false; }", "else if(call==23) { if(!definition_1(r,caller,23,pass)) return false; }"
MOVES = "        cell *from=argument(r,f,s,j);\n        pass[j]=*from;\n"
CHECK = "    const argument_set *own=find_set(r,f,i);\n"
SAW = (PROGRAM, "if(!a1_hand(r,&f,17,pass)) goto stop;\n", "if(!a1_hand(r,&f,17,pass)) { fprintf(stderr,\"%d\\n\",!!f.cells[7].box); goto stop; }\n")  # is the first argument still where it was?
BAD = (RUNTIME, CHECK, "    argument(r,f,s,1)->gen^=1;\n" + CHECK)
LATE = [(RUNTIME, "    for (size_t j=0;j<s->arity;++j) {\n        const ticket *paid=owner(", "    for (size_t j=0;j<1;++j) {\n        const ticket *paid=owner("),
        (RUNTIME, MOVES, MOVES.replace("        pass", "        if (!owner(r,f,from,0,\"hand\")) return false;\n        pass"))]

# name, edits, start, the line it is about, exit, stderr, what is printed, what the live record must say (None: an exit that is not 0, or values that were held)
TWINS = [
    ("a binder goes before the first argument has read it", [(PROGRAM, step(12), gone(3) + step(12)), (PROGRAM, END, END.replace(gone(3), ""))], "pass-on", ("local", 4), 2, FAULT("empty read source f.n4"), HEAD, None),
    ("a parameter goes before the last argument has read it", [(PROGRAM, step(16) + END, gone(0) + step(16) + END.replace(gone(0), ""))], "pass-on", ("local", 6), 2, FAULT("empty read source f.n"), HEAD, None),
    ("a binder never goes", [(PROGRAM, END, END.replace(gone(3), ""))], "pass-on", NEXT, 2, FAULT("a frame handed over with a value"), HEAD, None),
    ("a parameter goes after the hand over", [(PROGRAM, END, END.replace(gone(0), "").replace("return true;\n", gone(0) + "return true;\n"))], "pass-on", NEXT, 2, FAULT("a frame handed over with a value"), HEAD, None),
    ("a binder goes twice", [(PROGRAM, END, END.replace(gone(3), gone(3, 3)))], "pass-on", NEXT, 2, FAULT("empty f.n4"), HEAD, None),
    ("an argument goes with the parameters", [(PROGRAM, END, END.replace(gone(0), gone(0, 7)))], "pass-on", NEXT, 2, FAULT("empty read source f.t4"), HEAD, None),
    ("the second argument is written over before it is read", [(RUNTIME, MOVES, "        if (!j) *argument(r,f,s,1)=*argument(r,f,s,0);\n" + MOVES)], "pass-on", NEXT, 2, FAULT("holder pair"), OTHER, None),
    ("the arguments arrive in another order", [(RUNTIME, MOVES, MOVES.replace("pass[j]", "pass[s->arity-1-j]")), (RUNTIME, ".holder=pass+j;", ".holder=pass+s->arity-1-j;")], "pass-on", NEXT, 0, "", OTHER, {}),
    ("the second argument is bad: nothing has moved", [BAD, SAW], "pass-on", NEXT, 2, "1\n" + FAULT("ticket generation"), HEAD, None),
    ("a check after the first move", [BAD, SAW, *LATE], "pass-on", NEXT, 2, "0\n" + FAULT("ticket generation"), HEAD, None),
    ("the parameters keep the commit of the call before", [(PROGRAM, OPENING, OPENING.replace(".bound=r->prefix,", ".bound=r->prefix-1,"))], "pass-on", NEXT, 0, "", OTHER, {}),
    ("the new activation has the number of the old one", [(PROGRAM, OPENING, OPENING.replace(".number=r->activation,", ".number=r->activation-1,"))], "pass-on", NEXT, 0, "", OTHER, {}),
    ("a read names the parameters of the first definition", [(RECORDS, "S(f->caller?r->im->nodes[f->call].formals", "S(f->caller?r->im->nodes[A1_WAITING(f)].formals")], "pass-on", NEXT, 0, "", OTHER, {}),
    ("the value names the last call in place of the one that waits", [(RUNTIME, "    r->waiting=f->origin;\n", "    r->waiting=(producer){f->origin.site,f->origin.visit,r->prefix};\n")], "pass-on", ("local", -1), 0, "", OTHER, {}),
    ("the origin does not go along", [(RUNTIME, "        if (r->handed) f->origin=r->waiting;\n", "")], "bare-none", None, 2, FAULT("full destination projection"), None, None),
    ("the driver calls the definition of another site", [(PROGRAM, WAY1, WAY1.replace("definition_2", "definition_1"))], "pass-on", NEXT, 2, FAULT("ticket table"), OTHER, None),
    ("two ways of the driver change places", [(PROGRAM, WAY1, WAY1.replace("definition_2(r,caller,17", "definition_1(r,caller,23")), (PROGRAM, WAY2, WAY2.replace("definition_1(r,caller,23", "definition_2(r,caller,17"))],
     "pass-on", NEXT, 2, FAULT("a definition entered for another call"), HEAD, None),
    ("the driver has no way for a site", [(PROGRAM, WAY1, "if(call==17) return a1_lost(r);")], "pass-on", NEXT, 2, FAULT("a call without its way"), HEAD, None),
    ("the driver stops after one call", [(PROGRAM, "} while((call=r->handed));", "} while(0);")], "pass-on", NEXT, 2, FAULT("record cell"), HEAD, None),
    ("the call that is handed over also closes the set of the caller", [(RUNTIME, "    r->waiting=f->origin;\n", "    pop_set(r,false);\n    r->waiting=f->origin;\n")], "waits", None, 2, FAULT("argument set closed"), None, None),
    ("the 64th frame hands over, but asks for a frame", [(PROGRAM, step(13, "tail"), step(13))], "at-the-limit", None, 3, FAULT("stack guard"), OTHER, None),
    ("the last argument is not carried", [(RUNTIME, "pass[j]=j<r->im->nodes[call].arity?", "pass[j]=j+1<r->im->nodes[call].arity?")], "pass-on", ("local", 2), 2, FAULT("empty read source f.s"), HEAD, None),
    ("the first argument is carried to every place", [(RUNTIME, "?given[j]:(cell){0};", "?given[0]:(cell){0};")], "pass-on", ("local", 1), 2, FAULT("holder pair"), HEAD, None),
    ("the call that is handed over asks for a frame", [(PROGRAM, END, END.replace("a1_tail", "a1_step"))], "pass-on", None, 0, "", SAME, {}),  # below the limit no record tells
]

# Wrong texts for the check of the image: in f, and in the driver.
IN_F = [
    ("the call that is handed over has not paid", [(step(17, "tail"), "")]),
    ("it has paid as a step", [(step(17, "tail"), step(17))]),
    ("another site is handed over", [(hand(17), hand(18))]),
    ("a release is missing", [(gone(3), "")]),
    ("a release after the hand over", [(gone(0) + hand(17), hand(17).replace("return true;\n", gone(0) + "return true;\n"))]),
    ("the function goes on after the hand over", [(hand(17), hand(17).replace("return true;\n", "a1_close(r,&f);\nreturn true;\n"))]),
    ("the definition says no after the hand over", [(hand(17), hand(17).replace("return true;", "return false;"))]),
    ("the definition calls its driver", [(hand(17), "{ cell more[4]={{0}};\nif(!group_1(r,&f,17,more)) goto stop; }\nreturn true;\n")]),
    ("it says yes after the payment, on one of two ways", [(step(17, "tail"), step(17, "tail") + "if(f.number&1) return true;\n")]),
    ("it says yes after the releases, on one of two ways", [(hand(17), "if(f.number&1) return true;\n" + hand(17))]),
    ("a refused hand over begins the function's work again", [(step(12), "over:\n" + step(12)), (hand(17), hand(17).replace("stop", "over"))]),
    ("the answer of the hand over is not read", [(hand(17), "a1_hand(r,&f,17,pass);\nreturn true;\n")]),
    ("a refused payment hands over", [(step(17, "tail"), unheard(step(17, "tail")))]),
    ("a refused release hands over", [(gone(0) + hand(17), unheard(gone(0)) + hand(17))]),
    ("the definition says yes after a refused step", [(step(12), step(12).replace("goto stop", "return true"))]),
]
CARRY = "a1_carry(r,call,given,pass,3);\n"
IN_DRIVER = [
    ("the arguments of the first call stay with the caller", [(CARRY, "(void)given;\n")]),
    ("they are carried twice", [(CARRY, CARRY * 2)]),
    ("they are carried again at each turn", [(CARRY + "do {\n", "do {\n" + CARRY)]),
    ("they are carried on one of two ways", [(CARRY, "if(call&1) " + CARRY)]),
    ("a way calls another definition", [(WAY1, WAY1.replace("definition_2", "definition_1"))]),
    ("a way has another site's number", [(WAY1, WAY1.replace("caller,17", "caller,23"))]),
    ("two ways change places", [(WAY1, WAY1.replace("definition_2(r,caller,17", "definition_1(r,caller,23")), (WAY2, WAY2.replace("definition_1(r,caller,23", "definition_2(r,caller,17"))]),
    ("a way is missing", [(WAY1, "if(call==17) return a1_lost(r);")]),
    ("the driver goes on after a refusal", [(WAY1, WAY1.replace("return false;", "continue;"))]),
    ("a refusal may never end", [(WAY1, WAY1.replace("return false;", "{ while(r->handed) {} return false; }"))]),
    ("the driver says yes when it has no way", [("else return a1_lost(r);", "else { a1_lost(r); return true; }")]),
    ("the driver turns without a call", [("else return a1_lost(r);", "else continue;")]),
    ("the driver stops after one call", [("} while((call=r->handed));", "} while(0);")]),
    ("the driver doesn't look again", [("} while((call=r->handed));", "} while(r->handed);")]),
    ("the driver says no at the end", [("return true; }", "return false; }")]),
    ("the driver takes any other site for the end", [("else return a1_lost(r);", "else return true;")]),
]
RIGHT = ("pass-on", "waits", "by-rules", "bare-none", "entry-in-it", "at-the-limit", "widens", "wide")  # wide: GCC writes an array of 12 places otherwise than one of 3


def after(build, out):
    report = list(a1_jumps.counted(build, [r for r in ROWS if not r["name"].startswith("cut")], STARTS))
    for part, wrong, changed in (("f", IN_F, "definition_1"), ("driver", IN_DRIVER, "group_1")):
        (out / part).mkdir()
        report += a1_jumps.texts(out / part, STARTS, RIGHT if part == "f" else (), wrong, "pass-on", changed)
    return report


if __name__ == "__main__":
    sys.exit(a1_analysis.main(TABLE, TWINS, __doc__, after))
