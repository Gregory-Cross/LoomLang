"""edge.py FIRST SECOND EVALUATOR WORK [FAULT] : a program at its own limit on open calls (5) while something else goes wrong, images of both trees, Linux.
FAULT is one of the planted ones below: it is put into SECOND's units, and the check must then fail. Everything is asked of the images alone, no kept test is used."""
import collections, json, os, resource, subprocess, sys, tempfile
from pathlib import Path
FAULTS = {   # unit, old, new
 "1 the limit counts as an answer": ("m1_runtime.c", "            if (deep) e.state=HOST; else\n", "            if (deep) { e.state=HOST; r->controlled=true; } else\n"),
 "2 a stop ordered at the limit counts as the limit": ("m1_runtime.c", "    if (here) { r->controlled=true; return true; }\n", "    if (here) return true;\n"),
 "3 any schedule makes the limit an answer": ("m1_runtime.c", "            if (deep) e.state=HOST; else\n", "            if (deep) { e.state=HOST; r->controlled=!r->o->schedule; } else\n"),
 "4 edition 3 gets the new exit too": ("m1_runtime.c", "#ifdef LOOM_A4\n            /* A limit", "#ifdef LOOM_A3\n            /* A limit"),
 "5 the limit's name hides a failure after its line": ("m1_runtime.c", "        r.fault=r.transport_stop?\"record transport\":r.resource;\n", "        r.fault=r.cause==stack_guard?stack_guard:r.transport_stop?\"record transport\":r.resource;\n"),
 "6 the memory guard gets the limit's name": ("m1_runtime.c", "if (r.cause==stack_guard) r.fault=stack_guard;", "r.fault=stack_guard;"),
 "7 a closed error stream makes the exit 0": ("child.c", 'fprintf(stderr, "m1 child: %s\\n", why ? why : "unexpected program status");', 'if (fprintf(stderr, "m1 child: %s\\n", why ? why : "unexpected program status")<0 || fflush(stderr)) return 0;')}
if len(sys.argv) > 2 and sys.argv[2] == "units":
    T = Path(sys.argv[1]); sys.path.insert(0, str(T / "compiler/m2/machine")); import a1_bundle, a1_emit
    for l in sys.stdin.buffer:
        b = l; u, _ = a1_bundle.bundle(b, "production", None, 0, depth=5)
        print(json.dumps([{n: x.decode() for n, x in u.items()}, a1_emit.prepare(b, "ordinary")[1].hex()]), flush=True)
    sys.exit()
FIRST, SECOND, EV, WORK = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3], Path(sys.argv[4]).resolve(); FAULT = sys.argv[5] if len(sys.argv) > 5 else None
WORK.mkdir(parents=True); SHIM = FIRST / "compiler/m2/editions/E3/tests/linux"
(WORK / "fail.c").write_text("""#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
#include <errno.h>
static long at=-1,n; static int no(void) { if (at<0) { const char *e=getenv("FAIL_AT"); at=e?atol(e):0; } return at && (getenv("ONCE")?++n==at:++n>=at); }
void *malloc(size_t s) { static void *(*f)(size_t); if (!f) f=dlsym(RTLD_NEXT,"malloc"); if (no()) { errno=ENOMEM; return 0; } return f(s); }
void *realloc(void *p,size_t s) { static void *(*f)(void *,size_t); if (!f) f=dlsym(RTLD_NEXT,"realloc"); if (no()) { errno=ENOMEM; return 0; } return f(p,s); }
void *calloc(size_t a,size_t s) { static void *(*f)(size_t,size_t); if (!f) f=dlsym(RTLD_NEXT,"calloc"); if (no()) { errno=ENOMEM; return 0; } return f(a,s); }
"""); subprocess.run(["gcc", "-shared", "-fPIC", "-w", "-o", str(WORK / "fail.so"), str(WORK / "fail.c"), "-ldl"], check=True)
def raw(d): return (json.dumps(d, sort_keys=True, separators=(",", ":")) + "\n").encode()
def start(profile="a4-pair", plan=None, W=1000):
    return dict(batch="T", start="edge", selection=["f", "c", 2], admissions=dict(h="input"), offered=["h"], builtin_pool=[], grant=dict(W=W, C=1000), pool=dict(input=5, one=1), declarations={},
        context=dict(admission="A", admission_map="M", build="B", program="P", export="b", scope="serial-root", schedule=plan or "no-external-interruption", descriptors=dict(canonical="K0", hash="H0", profile=profile)),
        program=dict(entry="main", definitions=dict(main=dict(parameters=["x"], root="r", sites=dict(a=["local", "main.x"], r=["call", "f", ["a"]])), f=dict(parameters=["x"], root="r", sites=dict(a=["local", "f.x"], c=["call", "f", ["a"]], k=["literal", "one"], r=["prim", "add", ["c", "k"]])))))
helper = {t: subprocess.Popen([sys.executable, "-B", __file__, str(t), "units"], stdin=subprocess.PIPE, stdout=subprocess.PIPE) for t in {FIRST, SECOND}}
made = {}
def image(t, d, second):
    h = helper[t]; h.stdin.write(raw(d)); h.stdin.flush(); u, wire = json.loads(h.stdout.readline())
    if second and FAULT:
        n, a, b = FAULTS[FAULT]; assert u[n].count(a) == 1, (n, a, u[n].count(a)); u[n] = u[n].replace(a, b)
    key = json.dumps(u, sort_keys=True)
    if key not in made:
        f = WORK / ("i%d" % len(made)); f.mkdir()
        for n, x in u.items(): (f / n).write_text(x)
        subprocess.run(["gcc", "-std=c11", "-O0", "-w", "-I", str(SHIM), *sorted(n for n in u if n.endswith(".c")), "-o", "p"], cwd=f, check=True); made[key] = f / "p"
    return made[key], bytes.fromhex(wire)
def run(p, wire, room=None, fail=0, err=None, once=False):
    """room: so many bytes fit on standard output. fail: from this request on there is no storage, or with once for this request alone. err: standard error is closed, or full"""
    r, w = os.pipe(); env = dict(LOOM_M1_READY=str(w)); env.update(dict(FAIL_AT=str(fail), LD_PRELOAD=str(WORK / "fail.so")) if fail else {}, **(dict(ONCE="1") if once else {}))
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as said:
        def before():
            import signal; signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
            if room is not None: resource.setrlimit(resource.RLIMIT_FSIZE, (room,) * 2)
            if err == "closed": os.close(2)
        c = subprocess.run([str(p)], input=wire, stdout=out, stderr=open("/dev/full", "wb") if err == "full" else said, pass_fds=(w,), env=env, preexec_fn=before, timeout=60).returncode
        os.close(r); os.close(w); out.seek(0); said.seek(0); return c, out.read(), said.read().decode()
seen, bad = collections.Counter(), []; WORDS = "m1 child: stack guard\n"; order = lambda visit, after, cause="stack guard": dict(selection=["f", "c", visit], after=after, cause=cause)
def pair(d): return image(FIRST, d, False), image(SECOND, d, True)
def same(what, a, b, own):
    """own: the whole stop of the limit went out in both. Then 0 becomes 3 with the words; else nothing changes"""
    ok = a[:1] + a[2:] == (0, "") and b == (3, a[1], WORDS) if own else a == b
    seen[what] += 1; bad.extend([] if ok else [[what, a[0], a[2], b[0], b[2], a[1] == b[1]]])
(p, wire), (q, _) = pair(start()); whole = run(p, wire); lines = whole[1].splitlines(True); size = len(whole[1])
assert whole[0] == 0 and b'"stop":{"cause":"stack guard"}}' in lines[-1], whole[0::2]
same("the limit", whole, run(q, wire), True)
places = sorted({*range(size - len(b"".join(lines[-2:])) - 2, size, 47), *range(size - 3, size), *(size - len(lines[-1]) + k for k in (-1, 0, 1))})
for room in places:
    a, b = run(p, wire, room=room), run(q, wire, room=room); same("the output takes less than the stop and its end", a, b, False); assert a[0] == 3
n = 1
while True:                                                   # every request for storage, from the first that a whole run makes to its last
    a, b = run(p, wire, fail=n), run(q, wire, fail=n); own = a[0] == 0
    guard = '"memory guard"' in a[1].decode(); same("no storage: " + ("the limit and its end are out" if own else "after the limit's line" if b'"cause":"stack guard"' in a[1] else "own stop, memory guard" if guard else "earlier"), a, b, own)
    if own: break
    n += 1; assert n < 5000
for k in range(1, n):
    a, b = run(p, wire, fail=k, once=True), run(q, wire, fail=k, once=True); full = a[2] == "m1 child: memory guard\n" and b"public-projection" in a[1]
    same("one request without storage: " + ("a whole own stop, memory guard" if full else "exit %d" % a[0]), a, b, a[0] == 0)
for err in ("closed", "full"):
    a, b = run(p, wire, err=err), run(q, wire, err=err); seen["standard error " + err] += 1; bad += [] if (a[0], b[0], a[1] == b[1]) == (0, 3, True) else [["standard error " + err, a[0], b[0]]]
for after in ("before-quote", "hold", "commit"):
    for visit in (3, 4, 5):
        for cause in ("stack guard", "memory guard", "tea"):
            d = start(plan=order(visit, after, cause)); (p, wire), (q, _) = pair(d); same("a schedule", run(p, wire), run(q, wire), visit == 5 or visit == 4 and after == "commit")
            due = subprocess.run([EV, "T/edge", "ordinary", "program-stdin", str(len(raw(d)))], input=raw(d), capture_output=True, preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (1 << 24,) * 2))
            got = run(q, wire); seen["a schedule, against the evaluator"] += 1
            if (got[0] == 0) != (due.stdout == got[1]): bad.append(["exit 0 and the evaluator's record don't go together", after, visit, cause, got[0]])
last = None
for W in range(1, 60):                                        # the work ends just at the limit's call: a refusal, exit 0. One unit more: the limit
    d = start(W=W); (p, wire), (q, _) = pair(d); a = run(p, wire); own = b'"cause":"stack guard"' in a[1]; same("the work ends", a, run(q, wire), own)
    if own: last = W; break
assert last, "the limit was never met"
(p, wire), (q, _) = pair(start("a3b-pair")); a, b = run(p, wire), run(q, wire); assert b'"cause":"stack guard"' in a[1]; same("edition 3 at its limit", a, b, False); seen["edition 3, one image" if p.read_bytes() == q.read_bytes() else "edition 3, OTHER IMAGE"] += 1
print(json.dumps(dict(fault=FAULT, work_that_meets_the_limit=last, requests=n, seen=dict(seen), bad=len(bad), first=bad[:2]))); sys.exit(bool(bad))
