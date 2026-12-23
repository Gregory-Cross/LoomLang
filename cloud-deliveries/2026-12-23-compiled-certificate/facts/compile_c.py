from compile import *
import compile as c
loose = [f for f in FLAGS if f != "-Werror"]
quiet = [f for f in loose if not f.startswith("-W")]
def named_doc(name):
    d = json.loads(LEAF); d["program"]["definitions"]["d"] = dict(parameters=["p"], root=name, sites={name: ["local", "d.p"]}); d["selection"] = ["d", name, 1]
    return rig.raw(d)
d = named_doc("n??="); w = units(d)
hand = edit(w, "program.c", r"n\077\077\075", "n??=", 2)
trial("??= , -std=c11 -Wall -Werror", hand, run=[d])
trial("??= , -std=c11 without warnings", hand, flags=quiet, run=[d])
trial("??= , -std=gnu11 without warnings", hand, flags=[f.replace("c11", "gnu11") for f in quiet], run=[d])
GET = next(x for x in docs.contributor() if b'"get"' in x and b'"length"' in x)
g = units(GET)
trial("GET and LENGTH exchanged in the enum, a start with both", edit(g, "a1.h", "TUPLE,GET,LENGTH,CASE", "TUPLE,LENGTH,GET,CASE"), run=[GET])
u = units()
noproj = edit(u, "program.c", "if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }\n", "")
trial("no projection", noproj, run=[LEAF])
r = rig.run(HERE / "w/trial/image", rig.a1_emit.prepare(LEAF, "ordinary")[1]); print("   exit", r[0], "lines", r[1].count(b"\n"), "live", r[3])
for text, why in (("return M1_DONE;", "return M1_OK;"), ):
    trial("a normal end returns M1_OK", edit(u, "program.c", text, why), run=[LEAF])
    r = rig.run(HERE / "w/trial/image", rig.a1_emit.prepare(LEAF, "ordinary")[1]); print("   exit", r[0], r[2])
# the runtime's tables are static: one run for each process
