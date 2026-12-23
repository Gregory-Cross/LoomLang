"""Planted faults: does each kind of check fail when it should?  python plants.py [CONFIG]
Each row edits the C text of one image (the repository is untouched), says what must be seen, and which run shows it."""
import sys, time
from concurrent.futures import ThreadPoolExecutor
import lab, own

R, A, C, N = "m1_runtime.c", "m1_records.c", "child.c", "m1_nat.c"
SMALL = dict(own.programs())
SUM = own.doc("sum", own.tree(own.add(own.V("d.p"), own.V("d.p"))), dict(own.NUMBERS, x=2**64 - 1), "x")[1]
ROWS = [ # name, config or None for every address build, start, edits, env of the run, what must be in the verdict
    ("a tuple's block one slot short", "asan", "every-form-small", [(R, "block *b=calloc(1,sizeof *b+slots*sizeof *b->slot);", "block *b=calloc(1,sizeof *b+(slots?slots-1:0)*sizeof *b->slot);")], {}, "heap-buffer-overflow"),
    ("limbs one short", "asan", "sum", [("m1_admission.c", "*count=(bits-1)/32+1;", "*count=(bits-1)/32+(bits<33);")], {}, "inner fault: m1 child: digit fill"),
    ("a result released too early", "asan", "payload-last-holder", [("a1_analysis.h", "++kept->refs; live_acquire();", "live_acquire();")], {}, None),
    ("a leaked key", "asan", "sum", [(R, "static void forget(key *k) {\n    if (k) { m1_nat_clear(&k->digits); free(k); }", "static void forget(key *k) {\n    if (k) { free(k); }")], {}, "LeakSanitizer"),
    ("a reservation leaked when an allocation fails", "asan", "sum", [(R, "if (m1_nat_copy(&k->digits,n)!=NAT_OK) { free(k); return NULL; }", "if (m1_nat_copy(&k->digits,n)!=NAT_OK) { return NULL; }")], "alloc", "LeakSanitizer"),
    ("a failed allocation not tested", "asan", "sum", [(R, "if (b) live_allocated();\n    if (b) b->arity=slots;", "live_allocated();\n    b->arity=slots;")], "alloc", "null pointer"),
    ("a retain without a count", "asan", "every-form-small", [(R, "for (size_t j=0;j<e->box->arity;++j) { ++e->box->slot[j]->refs; live_acquire(); }", "for (size_t j=0;j<e->box->arity;++j) { ++e->box->slot[j]->refs; }")], {}, "evidence"),
    ("a shift by 32 or more", "asan", "sum", [("m1_admission.c", "unsigned v=(n->limbs[i/32]>>(i%32))&1u;", "unsigned v=(n->limbs[i/32]>>i)&1u;")], {}, "shift exponent"),
    ("limbs not cleared", "msan", "sum", [(N, "n->limbs = calloc(capacity, sizeof *n->limbs);", "n->limbs = malloc(capacity * sizeof *n->limbs);")], {}, "MemorySanitizer"),
    ("an entry read past the pool, for LOOM_TIGHT=1 only", "asan", "sum", [(R, "for (size_t i=0;i<r->o->pool_count;++i) {\n        const m1_natural_entry *e=r->o->pool+i;\n        if (!is_natural(e)) continue;\n        m1_nat value={0};",
     "for (size_t i=0;i<=r->o->pool_count;++i) {\n        const m1_natural_entry *e=r->o->pool+i;\n        if (!is_natural(e)) continue;\n        m1_nat value={0};")], {}, "heap-buffer-overflow"),
]


def main():
    chosen = sys.argv[1:] or ["gcc-asan", "clang-asan", "clang-msan"]

    def one(x):
        (name, kind, start, edits, env, want), config = x
        raw = SUM if start == "sum" else SMALL[start]
        image, _ = lab.build(raw, config, edits=edits)
        offer = lab.offer_of(raw, "ordinary", True)
        seen = [lab.verdict(lab.run(image, offer))] if env != "alloc" else [lab.verdict(lab.run(image, offer, LOOM_FAIL_ALLOC=k)) for k in range(1, 90)]
        seen = [s for s in seen if s]
        healthy = lab.verdict(lab.run(lab.build(raw, config)[0], offer))
        return name, config, not healthy and any(not want or want in s for s in seen), (seen or ["nothing seen"])[0][-160:]
    jobs = [(r, c) for r in ROWS for c in chosen if r[1] in c and (lab.TIGHT or "TIGHT" not in r[0])]
    t0, bad = time.time(), 0
    with ThreadPoolExecutor(2) as pool:
        for name, config, ok, text in pool.map(one, jobs):
            bad += not ok
            print("seen  " if ok else "MISSED", config, "|", name, "|", text)
    print(len(jobs), "planted,", bad, "missed,", f"{time.time()-t0:.0f} s")
    sys.exit(bool(bad))


main()
