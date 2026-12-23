"""The runtime's own answer to a broken owner: does the code after an inner fault stay inside its memory?  python broken.py CONFIG
Edits break a slot or a count. The image must say so with exit 2 and no sanitizer may speak. (A dead block whose storage is really gone is
read by the live check itself. That is a use after free by plan of the plant, so those rows run in the development build, which keeps dead blocks.)"""
import sys
import lab, own
R, AN = "m1_runtime.c", "a1_analysis.h"
FILLED = "for (size_t j=0;j<e->box->arity;++j) { ++e->box->slot[j]->refs; live_acquire(); }"
small = dict(own.programs())
BOTH, DEV = ("production", "development"), ("development",)
ROWS = [
    ("an empty slot of a formed tuple", BOTH, "loop-nest-3", [(R, FILLED, FILLED + "\n    if (A1_FILLED(e) && e->box->arity==2 && r->formed==4) { --e->box->slot[1]->refs; e->box->slot[1]=NULL; }")]),
    ("an empty slot of a pool tuple", BOTH, "every-form-tuple", [(R, "c->made[i]=b; r->pool[r->registered++]=b;", "c->made[i]=b; r->pool[r->registered++]=b; if (b->arity==2) { --b->slot[0]->refs; b->slot[0]=NULL; }")]),
    ("an owner not counted for a formed tuple's slot", DEV, "loop-nest-3", [(R, FILLED, "for (size_t j=0;j<e->box->arity;++j) { live_acquire(); }")]),
    ("a payload not retained by an analysis", DEV, "payload-last-holder", [(AN, "++kept->refs; live_acquire();", "live_acquire();")]),
    ("a pool block not counted for a slot", DEV, "every-form-tuple", [(R, "for (size_t j=0;j<e->arity;++j) { ++b->slot[j]->refs; live_pool_acquire(); }", "for (size_t j=0;j<e->arity;++j) { live_pool_acquire(); }")]),
    ("a fixed sum over the account", BOTH, "numbers-1", [(R, "static bool form(run *r,activation *f,event *e) {", "static bool form(run *r,activation *f,event *e) { r->spent.w=SIZE_MAX-1;")]),
]
bad = 0
for name, modes, start, edits in ROWS:
    for mode in modes:
        raw = small[start]
        image, _ = lab.build(raw, sys.argv[1], mode, edits=edits)
        code, out, err, live = lab.run(image, lab.offer_of(raw, "ordinary", True, dict(W=10**30, C=10**30)))
        loud = any(m in err for m in lab.MARKS)
        ok = code == 2 and not loud
        bad += not ok
        print("ok " if ok else "LOOK", name, mode, "exit", code, err.decode(errors="replace")[:110 if ok else 1500].strip(), live and live["evidence"])
sys.exit(bool(bad))
