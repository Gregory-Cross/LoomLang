"""refused.py FIRST LAST COUNT EACH: memory refused. COUNT programs of gen.py that hand over at least once. The K-th request for memory (malloc, calloc,
realloc) gives nothing, for up to EACH values of K spread over the run, and once every request from K on fails. The run must end by itself with exit 3 or
2, print whole lines that begin as the evaluator's do up to a stop for memory, and give everything back."""
import collections, concurrent.futures as cf, json, subprocess, sys, time
import gen, rig
from stops import events_of, handed, plenty
WRAP = r"""
#include <stdio.h>
#include <stdlib.h>
void *__real_malloc(size_t); void *__real_calloc(size_t,size_t); void *__real_realloc(void *,size_t);
static long seen,first,last=-1;
static int refuse(void) {
    if (last<0) { const char *a=getenv("FIRST"),*b=getenv("LAST"); first=a?atol(a):0; last=b?atol(b):0; }
    ++seen; return seen>=first && seen<=last;
}
void *__wrap_malloc(size_t n) { return refuse()?NULL:__real_malloc(n); }
void *__wrap_calloc(size_t n,size_t m) { return refuse()?NULL:__real_calloc(n,m); }
void *__wrap_realloc(void *p,size_t n) { return refuse()?NULL:__real_realloc(p,n); }
__attribute__((destructor)) static void tell(void) { if (getenv("TELL")) fprintf(stderr,"seen %ld\n",seen); }
"""


def one(job):
    seed, each = job
    d = plenty(seed); d["grant"] = dict(W=3000, C=3000)
    es = events_of(d)
    if not handed(d, es) or len(es) > 260:
        return None
    data = rig.raw(d); at = rig.WORK / ("m%s" % seed)
    program = rig.image(rig.units(data), at, link=[str(rig.WORK / "wrap.o"), "-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc"])
    offer, ref = rig.wire(data, "ordinary"), rig.reference(data, "ordinary")[1].splitlines(True)
    total = int(rig.run(program, offer, TELL="1")[2].split()[-1])
    count, bad = collections.Counter(), []
    for k in sorted({1 + total * i // each for i in range(each)} | set(range(1, min(total, 12)))):
        for last in ({k, 10**9} if k % 5 == 0 else {k}):
            code, out, words, live = rig.run(program, offer, FIRST=str(k), LAST=str(last))
            lines = out.splitlines(True)
            same = next((i for i, (a, b) in enumerate(zip(lines, ref)) if a != b), min(len(lines), len(ref)))
            rest = lines[same:]
            whole = not out or out.endswith(b"\n")
            guard = all(b"memory guard" in x or b"analysis-subject-cut" in x or b"public-projection" in x for x in rest)
            back = rig.clean(live) if live else not out
            fine = code in (2, 3) and whole and guard and back or code == 0 and whole and back and (out == b"".join(ref) or rest and guard)
            count["exit %s%s" % (code, ", stop line" if rest else "")] += 1
            if not fine:
                bad.append([seed, k, last, code, words[-150:], len(lines), same, bool(live) and {q: live[q] for q in ("blocks_allocated", "blocks_freed", "owners_acquired", "owners_released", "held_before_close")}])
    import shutil; shutil.rmtree(at)
    return count, bad


if __name__ == "__main__":
    first, last, wanted, each = map(int, sys.argv[1:5]); t = time.time()
    (rig.WORK / "wrap.c").write_text(WRAP)
    subprocess.run(["gcc", "-c", str(rig.WORK / "wrap.c"), "-o", str(rig.WORK / "wrap.o")], check=True)
    total, bad, n = collections.Counter(), [], 0
    with cf.ProcessPoolExecutor(4) as pool:
        for r in pool.map(one, [(s, each) for s in range(first, last + 1)]):
            if r and n < wanted:
                total += r[0]; bad += r[1]; n += 1
    print(json.dumps(dict(programs=n, runs=sum(total.values()), seconds=round(time.time() - t), counts=dict(total), bad=bad[:8], bad_count=len(bad))))
    sys.exit(bool(bad))
