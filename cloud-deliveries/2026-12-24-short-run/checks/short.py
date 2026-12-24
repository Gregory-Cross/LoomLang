"""Programs with their record when something runs out: each request for storage refused, alone or with all later ones, and an output that takes only k bytes.
argv: list of folders under S, the first is the program of today. Each outcome is judged by E4-e: the bytes are the beginning of the record, or they have the
program's own stop `memory guard` at an event under its hold; the exit is 3."""
import collections, json, os, pathlib, resource, signal, subprocess, sys, tempfile
S = pathlib.Path(os.environ["S"]); sys.path.insert(0, str(S/"full/compiler/m2/machine")); import a1_emit
W = S/"work/short"; W.mkdir(parents=True, exist_ok=True); so = W/"fail.so"
if not so.exists():
    (W/"fail.c").write_text(r"""#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
#include <stdio.h>
#include <unistd.h>
#include <errno.h>
static long at=-1,n; static int no(void) { if (at<0) { const char *e=getenv("FAIL_AT"); at=e?atol(e):0; } ++n; return at && (getenv("ONCE")?n==at:n>=at); }
#define REAL(t,name,...) static t; if (!f) *(void **)&f=dlsym(RTLD_NEXT,name)
void *malloc(size_t s) { REAL(void *(*f)(size_t),"malloc"); if (no()) { errno=ENOMEM; return 0; } return f(s); }
void *realloc(void *p,size_t s) { REAL(void *(*f)(void *,size_t),"realloc"); if (no()) { errno=ENOMEM; return 0; } return f(p,s); }
void *calloc(size_t a,size_t s) { REAL(void *(*f)(size_t,size_t),"calloc"); if (no()) { errno=ENOMEM; return 0; } return f(a,s); }
__attribute__((destructor)) static void told(void) { const char *e=getenv("COUNT"); if (e) dprintf(atoi(e),"%ld",n); }
"""); subprocess.run(["gcc", "-shared", "-fPIC", "-w", "-o", str(so), str(W/"fail.c"), "-ldl"], check=True)
def run(p, offer, env={}, limit=None, sink=None):
    r, w = os.pipe(); f = tempfile.TemporaryFile(); f.write(offer); f.seek(0)
    def before():
        if limit is not None: signal.signal(signal.SIGXFSZ, signal.SIG_IGN); resource.setrlimit(resource.RLIMIT_FSIZE, (limit, limit))
    o = tempfile.TemporaryFile(); q = subprocess.Popen([str(p)], stdin=f, stdout=o, stderr=subprocess.PIPE, env={"LOOM_M1_READY": str(w), **env}, pass_fds=(w,), preexec_fn=before); os.close(w); e = q.communicate()[1]; os.close(r); o.seek(0); return q.returncode, o.read(), e
def judge(x, whole):
    c, o, e = x
    if whole.startswith(o): return "whole, exit %d" % c if o == whole else "beginning, exit %d" % c
    k = next(i for i in range(min(len(o), len(whole))) if o[i] != whole[i]); a = whole.rfind(b"\n", 0, k) + 1; line = o[a:].split(b"\n")[0]
    return ("own stop, exit %d" % c) if whole.startswith(o[:a]) and b'"stop":{"after":"hold","cause":"memory guard"' in line else "BAD, exit %d" % c
rows = [l.rstrip("\n").split("\t") for l in open(os.environ["LIST"])]
for i, (name, path) in enumerate(rows):
    offer = a1_emit.prepare(pathlib.Path(path).read_bytes(), "linked-exact")[1]; seen = {}
    if (S/sys.argv[1]/str(i)/"not").exists(): continue
    for t in sys.argv[1:]:
        p = S/t/str(i)/"program"; whole = run(p, offer)[1]; rd, wr = os.pipe(); r, w = os.pipe()
        f = tempfile.TemporaryFile(); f.write(offer); f.seek(0); q = subprocess.Popen([str(p)], stdin=f, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={"LOOM_M1_READY": str(w), "LD_PRELOAD": str(so), "COUNT": str(wr)}, pass_fds=(w, wr)); q.wait(); os.close(wr); n = int(os.read(rd, 99)); [os.close(x) for x in (rd, r, w)]
        tell, bytes_ = collections.Counter(), set()
        for once in ({"ONCE": "1"}, {}):
            for k in range(1, n + 1, max(1, n // 250)): x = run(p, offer, {"LD_PRELOAD": str(so), "FAIL_AT": str(k), **once}); tell["storage: " + judge(x, whole)] += 1; bytes_.add(x[1])
        cut = collections.Counter(); steps = sorted({*range(0, len(whole), max(1, len(whole) // 150)), len(whole) - 1})
        for k in steps: x = run(p, offer, limit=k); cut["disk: " + ("first k bytes, exit %d" % x[0] if x[1] == whole[:k] else "BAD")] += 1
        seen[t] = whole; print(name, t, "requests", n, dict(tell), dict(cut), "same record" if whole == seen[sys.argv[1]] else "OTHER RECORD", flush=True)
