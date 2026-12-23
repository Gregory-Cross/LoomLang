"""Three faults planted in the compiled program: the comparison with the evaluator must see each. usage: plant.py REPOSITORY EVALUATOR SHIM NEW_FOLDER"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import compiled as C
repo, exe, shim, out = sys.argv[1:5]; c = C.Compiler(repo, shim, out); bad = 0
P = [("mixed/MixA.json", ()), ("mixed/MixA.json", (("m1_runtime.c", ".request={1,0},.cause", ".request={2,0},.cause"),)),
     ("prices/add22-F.json", (("m1_runtime.c", "e->request.c=width;", "e->request.c=width+1;"),)),
     ("prices/compare21-F.json", (("a1_order.h", "x->width>y->width?A1_GREATER:A1_EQUAL", "A1_EQUAL"),))]
for name, edits in P:
    d = json.loads((pathlib.Path(repo) / "compiler/m2/editions/E3" / name).read_text()); p = c.build(d, "production", edits)
    same = [C.run(p, c.wire(d, o))[1] == C.reference(exe, d, o)[1] for o in ("ordinary", "linked-exact")]
    print(name, "healthy" if not edits else edits[0][2], "same" if all(same) else "DIFFERS")
