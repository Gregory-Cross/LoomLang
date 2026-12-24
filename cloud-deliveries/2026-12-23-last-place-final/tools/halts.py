"""halts.py stops|memory COUNT [FIRST]: on the first COUNT programs of draw.py with 12 to 120 paid events and at least two calls handed over in the run.
stops: a stop from outside at each event, at each of the three boundaries. memory: each request for storage fails, once alone and once with all after it."""
import collections, concurrent.futures as cf, copy, json, subprocess, sys, time
import draw, lab
WRAP = r"""
#include <stdio.h>
#include <stdlib.h>
void *__real_malloc(size_t); void *__real_calloc(size_t,size_t); void *__real_realloc(void *,size_t);
static long n,from=-1,to;
static int no(void) { if (from<0) { from=getenv("FROM")?atol(getenv("FROM")):0; to=getenv("TO")?atol(getenv("TO")):0; } ++n; return from && n>=from && n<=to; }
void *__wrap_malloc(size_t a) { return no()?0:__real_malloc(a); }
void *__wrap_calloc(size_t a,size_t b) { return no()?0:__real_calloc(a,b); }
void *__wrap_realloc(void *p,size_t a) { return no()?0:__real_realloc(p,a); }
__attribute__((destructor)) static void say(void) { if (getenv("SAY")) fprintf(stderr,"asked %ld\n",n); }
"""


def paid(doc):
    c, out, _ = lab.evaluated(lab.data_of(doc), "ordinary")
    rows = [json.loads(x) for x in out.splitlines()] if c == 0 else []
    return [x for x in rows if x.get("kind") == "private-event"]


def fits(seed):
    doc = draw.make(seed); es = paid(doc); lasts = draw.last_places(doc)
    return seed if 12 <= len(es) <= 120 and sum((e["definition"], e["occurrence"]) in lasts for e in es) >= 2 else None


def stops(seed):
    doc = draw.make(seed); es = paid(doc); lasts = draw.last_places(doc); count, bad = collections.Counter(), []
    at = lab.image(lab.texts(lab.data_of(doc)), lab.WORK / ("s%d" % seed))
    for n, e in enumerate(es):
        for k, after in enumerate(("before-quote", "hold", "commit")):
            d = copy.deepcopy(doc); spot = [e["definition"], e["occurrence"], e["visit"]]
            d["context"]["schedule"] = dict(selection=spot, after=after, cause="clock"); d["selection"] = spot
            raw = lab.data_of(d)
            for o in lab.BOTH:
                want, got = lab.evaluated(raw, o), lab.run(at, raw, o)
                v = lab.judge(want, got)
                if v == "equal" and want[1].count(b'"kind":"private-event"') != n + 1:
                    v = "the stop wasn't at its event"
                count[after + (", a call handed over" if tuple(spot[:2]) in lasts else "") + ": " + v] += 1
                if v != "equal":
                    bad.append([seed, n, after, o, v])
    at.unlink()
    return count, bad, len(es)


def memory(seed):
    doc = draw.make(seed); raw = lab.data_of(doc); want = lab.evaluated(raw, "ordinary")[1]; count, bad = collections.Counter(), []
    at = lab.image(lab.texts(raw), lab.WORK / ("m%d" % seed), link=[str(lab.WORK / "wrap.o"), "-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc"])
    total = int(lab.run(at, raw, "ordinary", SAY="1")[2].split()[-1])
    for k in range(1, total + 1):
        for to in (k, 10**9):
            code, out, err, live = lab.run(at, raw, "ordinary", FROM=str(k), TO=str(to))
            lines, right = out.splitlines(True), want.splitlines(True)
            same = next((i for i, (a, b) in enumerate(zip(lines, right)) if a != b), min(len(lines), len(right)))
            rest = lines[same:]
            own = not rest or b"memory guard" in rest[0] and all(b"analysis-subject-cut" in x or b"public-projection" in x for x in rest[1:])
            whole = not out or out.endswith(b"\n")
            back = lab.balanced(live) if live else not out
            good = whole and own and back and code == 3
            count["exit %s, %s%s" % (code, "a stop line of its own" if rest else "a beginning of the record", "" if good else " BAD")] += 1
            if not good:
                bad.append([seed, k, to, code, err[-120:], whole, own, live])
    at.unlink()
    return count, bad, total


if __name__ == "__main__":
    what, wanted, first = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 5001
    if what == "memory":
        (lab.WORK / "wrap.c").write_text(WRAP); subprocess.run(["gcc", "-c", str(lab.WORK / "wrap.c"), "-o", str(lab.WORK / "wrap.o")], check=True)
    t = time.time()
    with cf.ProcessPoolExecutor(4) as pool:
        seeds = [s for s in pool.map(fits, range(first, first + 12 * wanted), chunksize=8) if s][:wanted]
        count, bad, n = collections.Counter(), [], 0
        for c, b, k in pool.map(dict(stops=stops, memory=memory)[what], seeds):
            count += c; bad += b; n += k
    print(json.dumps(dict(what=what, programs=len(seeds), seeds=seeds, events_or_requests=n, runs=sum(count.values()), seconds=round(time.time() - t), counts=dict(sorted(count.items())), bad=bad[:12]), indent=1))
    sys.exit(bool(bad) or len(seeds) < wanted)
