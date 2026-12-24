"""python3 short.py TREE: the header of patch 1 against a write() that plays a script, my answers written down first.
A script is a list of what each write returns: a number of bytes, or an errno by name. After it, whole writes."""
import errno, itertools, json, pathlib, random, subprocess, sys, tempfile
T = pathlib.Path(sys.argv[1]).resolve(); C = r"""
#include <windows.h>
static int at, n_script; static long script[64]; static char out[64]; static size_t got; static int calls;
ssize_t played(int f, const void *b, size_t n) { (void)f; ++calls; long r = at<n_script ? script[at++] : (long)n;
  if (r<0) { errno=(int)-r; return -1; } if ((size_t)r>n) r=(long)n; memcpy(out+got,b,(size_t)r); got+=(size_t)r; return r; }
int main(int c, char **v) { int len=atoi(v[1]); for (int i=2;i<c;++i) script[n_script++]=atol(v[i]); DWORD sent=77;
  BOOL ok=WriteFile((HANDLE)1,"0123456789",(DWORD)len,&sent,NULL); printf("%d %u %.*s %d\n",ok,sent,(int)got,out,calls); return 0; }
"""
def want(n, script):
    """Windows' promise: ok and all bytes once, or not ok; or, where a write of nothing says no error, fewer bytes than asked, which the runtime takes for a broken stream."""
    got = 0
    for r in itertools.chain(script, itertools.repeat(10**6)):
        if r == -errno.EINTR: continue
        if r < 0: return 0, got
        k = min(r, n - got); got += k
        if k == 0 or got == n: return 1, got
rng = random.Random(4); fixed = [(10, []), (10, [3]), (10, [3, 3, 3, 1]), (10, [-errno.EINTR, 4, -errno.EINTR]), (10, [4, -errno.ENOSPC]), (10, [-errno.EPIPE]), (10, [4, -errno.EAGAIN]), (10, [0]), (10, [4, 0]), (0, []), (0, [-errno.EPIPE])]
rows = fixed + [(rng.randint(0, 10), [rng.choice([0, 1, 2, 3, 5, 9, -4, -4, -28, -32, -11]) for _ in range(rng.randint(0, 6))]) for _ in range(400)]
bad = 0; seen = {}
with tempfile.TemporaryDirectory() as t:
    pathlib.Path(t, "w.c").write_text(C); inc = ["-isystem", str(T / "compiler/linux")] if (T / "compiler/linux").is_dir() else []
    subprocess.run(["gcc", "-std=c11", "-Wall", "-Wextra", "-Werror", "-Dwrite=played", *inc, "-isystem", str(T / "compiler/m2/editions/E3/tests/linux"), "w.c", "-o", "w"], cwd=t, check=True)
    for n, script in rows:
        out = subprocess.run([t + "/w", str(n), *map(str, script)], capture_output=True, text=True).stdout.rstrip("\n").split(" "); ok, sent, data = int(out[0]), int(out[1]), out[2]
        w = want(n, script); right = (ok, sent) == w and data == "0123456789"[:w[1]]; bad += not right; k = "whole" if w == (1, n) else "error" if not w[0] else "ends short"; seen[k] = seen.get(k, 0) + 1
        if (n, script) in fixed or not right and bad < 8: print("ok  " if right else "BAD ", n, script, out)
print(len(rows), "scripts", seen, "wrong:", bad); sys.exit(bad > 0)
