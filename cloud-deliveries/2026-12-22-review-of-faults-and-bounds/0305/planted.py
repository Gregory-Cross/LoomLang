"""Faults in a copy of the C text: which comparisons see them. The first three are the task's (price, record field, stop); the others stand in forms that the
drawn programs of 0305 never reach. Two sets of documents: 300 of the author's pairs, and own documents.
python3 -B planted.py REPO TOOLS REF NEW_FOLDER DOCS.jsonl SEED"""
import json, random, sys
import own_programs as own
from own_compare import family
from images import Side
FAULTS = {"none": (),
    "price: compare of unequal widths costs one more": (("a1_order.h", "(a==b?1+2*m:1)", "(a==b?1+2*m:2)"),),
    "record: a tuple that is a hit says interned false": (("m1_records.c", 'P("{\\"header\\":{\\"arity\\":"); N(b->arity); P(",\\"kind\\":\\"tuple\\"},\\"interned\\":"); P(e->hit?"true":"false");', 'P("{\\"header\\":{\\"arity\\":"); N(b->arity); P(",\\"kind\\":\\"tuple\\"},\\"interned\\":"); P("false");'),),
    "stop: a stop asked for after the commit does not come": (("m1_runtime.c", 'if (e.state==PAID && due(r,i,"commit"))', 'if (e.state==PAID && false && due(r,i,"commit"))'),),
    "never reached: deficit set called short, not undetermined": (("m1_records.c", '"short":"undetermined"', '"short":"short"'),),
    "never reached: only the innermost open subject is cut": (("a1_analysis.h", '"analysis-subject-cut",NULL,0,NULL,stop,15);) {}', '"analysis-subject-cut",NULL,0,NULL,stop,15) && false;) {}'),),
    "never reached: the origin of a bare none always says visit 1": (("a1_analysis.h", 'P(",\\"origin\\":\\"Q-CaseNone\\",\\"site\\":"); S(s->site); P(",\\"visit\\":"); N(p.visit);', 'P(",\\"origin\\":\\"Q-CaseNone\\",\\"site\\":"); S(s->site); P(",\\"visit\\":"); N(1);'),)}
def main():
    repo, tools, ref, folder, docs, seed = sys.argv[1:]; side = Side(repo, tools, ref, folder)
    text = {(n, v): json.loads(d) for n, v, d in map(json.loads, open(docs))}; good = [k for k in text if (k[0], "funded") in text]
    drawn = random.Random(int(seed)).sample(sorted(k for k in good if k[1] != "funded"), 300)
    mine = [family(ref, x, 8) for x in [*range(1000, 1030), *own.by_hand()]]
    for name, edits in FAULTS.items():
        seen = 0
        for n, v in drawn:
            image = side.build("p%d" % n, text[n, "funded"], "production", edits); seen += not side.pair(image, text[n, v], "ordinary")[1]; image.unlink()
        hit = total = 0
        for n, ds in mine:
            try: image = side.build("o" + n, ds[0], "production", edits)
            except ValueError: continue
            for d in ds: total += 1; hit += not side.pair(image, d, "ordinary")[1]
            image.unlink()
        print("%-62s differ: %3d of 300 of 0305, %3d of %d own" % (name, seen, hit, total), flush=True)
main()
