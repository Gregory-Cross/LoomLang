"""false.py : a1_hand that says false (only behind a planted fault), and seen counts of the two orders of its checks. Also the exit rule of last.py against a planted fault"""
from lab import *
R = "m1_runtime.c"; docs = {r["name"]: r["start"] for r in json.loads((M2 / "development/a1_hand.json").read_bytes())}
CHECK = "    if (r->handed) return fail(r,\"a call handed over twice\");\n"
BAD = (R, CHECK, CHECK + "    if (r->prefix>40) r->im->tickets[argument(r,f,s,s->arity-1)->index].assigned=false;\n") # the ticket's mark, no cell
MOVE = "        cell *from=argument(r,f,s,j);\n        pass[j]=*from;\n"
LATE = [(R, "        if (!paid->assigned || paid->ordinal!=r->im->positions[own->offset+j].ordinal) return argument_fault(r,j,\"producer\");\n    }\n    A1_GUARD(frame_empty", "        (void)paid;\n    }\n    A1_GUARD(frame_empty"),
        (R, MOVE, MOVE.replace("        pass[j]", "        if (!r->im->tickets[from->index].assigned) return argument_fault(r,j,\"producer\");\n        pass[j]"))]
for name, e in (("false, checks before moves", [BAD]), ("false, a check behind the first move", [BAD, *LATE])):
    for n in ("pass-on", "hundred", "wide", "by-rules"):
        z = run(image(docs[n], edits=e), docs[n]); h = [q for q in z.trial["t"] if q[0].startswith("E4 hand")]
        print(name, "|", n, "| exit", z.exit, z.err, h[-2:], z.bad[:1])
d = own("nested"); f = image(d, 3, edits=[(R, "            if (deep) e.state=HOST; else\n", "            if (deep) { e.state=HOST; r->controlled=true; } else\n")])
e = plan(d, ("g", "o", 3), "commit", "stack guard"); z = run(f, e); y = run(image(d, 64), e); print("planted: the limit counts as an answer | exit", z.exit, z.cause, "| record is that of depth 64:", z.out == y.out)
