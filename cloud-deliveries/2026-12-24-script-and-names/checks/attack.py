"""python3 attack.py TREE EVALUATOR: my ten cases against the script, with what must come out written beside each. Every SAME that isn't due is an alarm."""
import json, os, pathlib, resource, subprocess, sys, tempfile, concurrent.futures as cf
T, EV = map(lambda p: pathlib.Path(p).resolve(), sys.argv[1:3]); START = T / "docs/start/first.json"; SUM = T / "docs/start/sum-4.json"
def go(t, name, cc=None, start=START, ev=EV, cwd=None, limits=None, folder=None, env=None, more=()):
    p = subprocess.run([sys.executable, "-B", str(T / "compiler/linux-compile.py"), str(start), str(folder or pathlib.Path(t, "out " + name)), *(["--cc", cc] if cc is not None else []), "--evaluator", str(ev), *more],
        capture_output=True, text=True, cwd=cwd or t, env={**os.environ, **(env or {})}, timeout=100, preexec_fn=(lambda: resource.setrlimit(resource.RLIMIT_STACK, limits)) if limits else None)
    return p.returncode, p.stdout, p.stderr
def script(t, name, text):
    f = pathlib.Path(t, name); f.parent.mkdir(exist_ok=True, parents=True); f.write_text("#!/bin/sh\n" + text); f.chmod(0o755); return str(f)
CASES = []
def case(n, title, want):
    return lambda f: CASES.append((n, title, want, f))
# want: words that must be in the output (first the verdict); SAME only where it is due
@case(0, "nothing wrong, gcc", "SAME")
def _(t): return go(t, "a")
@case(0, "nothing wrong, clang", "SAME")
def _(t): return go(t, "a", "clang")
@case(1, "a second compile that fails: no older program is run", "NOT COMPILED")
def _(t): return go(t, "a", script(t, "cc1", 'for a in "$@"; do [ "$a" = -c ] && exec gcc "$@"; done; [ "$1" = -dM ] && exec gcc "$@"; exit 1\n'))
@case(1, "a second compile that says yes and makes nothing", "NOT COMPILED")
def _(t): return go(t, "a", script(t, "cc1b", 'for a in "$@"; do [ "$a" = -c ] && exec gcc "$@"; done; [ "$1" = -dM ] && exec gcc "$@"; exit 0\n'))
@case(1, "the folder is there already", "exists already")
def _(t): d = pathlib.Path(t, "old"); d.mkdir(); (d / "program").write_text("x"); return go(t, "a", folder=d)
@case(2, "a compiler that ignores -fstack-usage (tcc)", "doesn't report how much stack")
def _(t): return go(t, "a", "tcc")
@case(2, "/bin/true as compiler", "doesn't report how much stack")
def _(t): return go(t, "a", "/bin/true")
@case(3, "frames said to be dynamic", "no fixed stack size")
def _(t): return go(t, "a", script(t, "cc3", 'gcc "$@" || exit 1; [ -f program.su ] && sed -i "s/static$/dynamic/" program.su; exit 0\n'))
@case(3, "gcc at -O2, which renames functions", "SAME|no fixed stack size")
def _(t): return go(t, "a", script(t, "cc3b", 'exec gcc "$@" -O2\n'), start=SUM)
@case(4, "the image's writes: disk full after 5,000 bytes", "BROKEN OFF")
def _(t): return go(t, "a", script(t, "cc4", '''case "$*" in *"-o program") cat > w.c <<'X'
#define _GNU_SOURCE
#include <unistd.h>
#include <errno.h>
#include <sys/syscall.h>
ssize_t write(int f,const void*b,size_t n){static long left=5000; if(f==1){ if(!left){errno=ENOSPC;return -1;} if((long)n>left) n=(size_t)left; left-=(long)n;} return syscall(SYS_write,f,b,n);}
X
exec gcc "$@" w.c;; esac; exec gcc "$@"\n'''), start=SUM)
@case(4, "the image's writes: pieces of 7 bytes", "SAME")
def _(t): return go(t, "a", script(t, "cc4b", '''case "$*" in *"-o program") cat > w.c <<'X'
#define _GNU_SOURCE
#include <unistd.h>
#include <sys/syscall.h>
ssize_t write(int f,const void*b,size_t n){ if(f==1&&n>7) n=7; return syscall(SYS_write,f,b,n);}
X
exec gcc "$@" w.c;; esac; exec gcc "$@"\n'''), start=SUM)
@case(4, "the image's writes: one byte lost, exit 0", "DIFFERENT")
def _(t): return go(t, "a", script(t, "cc4c", '''case "$*" in *"-o program") cat > w.c <<'X'
#define _GNU_SOURCE
#include <unistd.h>
#include <sys/syscall.h>
ssize_t write(int f,const void*b,size_t n){ static int k; if(f==1&&++k==9&&n>1){ syscall(SYS_write,f,b,n-1); return (ssize_t)n;} return syscall(SYS_write,f,b,n);}
X
exec gcc "$@" w.c;; esac; exec gcc "$@"\n'''), start=SUM)
@case(5, "a program that writes nothing and an evaluator that writes nothing", "BROKEN OFF")
def _(t): return go(t, "a", script(t, "cc5", 'case "$*" in *"-o program") echo "int main(void){return 0;}" > z.c; exec gcc z.c -o program;; esac; exec gcc "$@"\n'), ev=script(t, "ev5", "exit 0\n"))
@case(5, "a program that writes nothing", "BROKEN OFF|DIFFERENT")
def _(t): return go(t, "a", script(t, "cc5b", 'case "$*" in *"-o program") echo "int main(void){return 0;}" > z.c; exec gcc z.c -o program;; esac; exec gcc "$@"\n'))
@case(6, "a right record, then exit 3", "BROKEN OFF")
def _(t): return go(t, "a", script(t, "cc6", 'case "$*" in *"-o program") printf "#include <stdlib.h>\\n#include <unistd.h>\\n__attribute__((destructor)) static void f(void){_exit(3);}\\n" > z.c; exec gcc "$@" z.c;; esac; exec gcc "$@"\n'))
@case(6, "a right record, then a crash", "BROKEN OFF")
def _(t): return go(t, "a", script(t, "cc6b", 'case "$*" in *"-o program") printf "#include <stdlib.h>\\n__attribute__((destructor)) static void f(void){abort();}\\n" > z.c; exec gcc "$@" z.c;; esac; exec gcc "$@"\n'))
@case(6, "a right record and a word on standard error", "BROKEN OFF")
def _(t): return go(t, "a", script(t, "cc6c", 'case "$*" in *"-o program") printf "#include <unistd.h>\\n__attribute__((destructor)) static void f(void){if(write(2,\\"x\\",1)){}}\\n" > z.c; exec gcc "$@" z.c;; esac; exec gcc "$@"\n'))
@case(7, "no such compiler", "There is no compiler nogcc")
def _(t): return go(t, "a", "nogcc")
@case(7, "an empty name", "There is no compiler")
def _(t): return go(t, "a", "")
@case(7, "a folder", "There is no compiler")
def _(t): return go(t, "a", t)
@case(7, "a file that can't run", "There is no compiler")
def _(t): f = pathlib.Path(t, "text"); f.write_text("x"); return go(t, "a", str(f))
@case(7, "a name with words behind it", "There is no compiler")
def _(t): return go(t, "a", "gcc -O2")
@case(7, "a name that begins with -", "There is no compiler|expected one argument")
def _(t): return go(t, "a", "-gcc")
@case(7, "a compiler at a relative path, ./my gcc", "SAME")
def _(t): script(t, "my gcc", 'exec gcc "$@"\n'); return go(t, "a", "./my gcc")
@case(7, "blanks in every path", "SAME")
def _(t):
    d = pathlib.Path(t, "a b"); d.mkdir(); (d / "my start.json").write_bytes(START.read_bytes()); os.symlink(EV, d / "the evaluator")
    return go(t, "a", script(t, "a b/my gcc", 'exec gcc "$@"\n'), start=d / "my start.json", ev=d / "the evaluator", folder=d / "new one")
@case(8, "soft stack limit 512 KiB", "SAME")
def _(t): return go(t, "a", limits=(512 << 10, resource.getrlimit(resource.RLIMIT_STACK)[1]))
@case(8, "hard stack limit 1 MiB", "stack limit here is below")
def _(t): return go(t, "a", limits=(1 << 20, 1 << 20))
@case(9, "gcc -m32", "NOT COMPILED")
def _(t): return go(t, "a", script(t, "cc9", 'exec gcc -m32 "$@"\n'))
@case(9, "char unsigned", "SAME")
def _(t): return go(t, "a", script(t, "cc9b", 'exec gcc -funsigned-char "$@"\n'), start=SUM)
@case(10, "a compiler for another machine: is it said that nobody tried?", "never tried")
def _(t): return go(t, "a", script(t, "ccA", '[ "$1" = -dM ] && { printf "#define __GNUC__ 13\\n#define __aarch64__ 1\\n"; exit 0; }; exec gcc "$@"\n'))
@case(10, "through a pipe: the words say that it is one start", "one start|this start|SAME speaks")
def _(t): return go(t, "a")
def run(c):
    n, title, want, f = c
    with tempfile.TemporaryDirectory() as t:
        try: code, out, err = f(t)
        except subprocess.TimeoutExpired: code, out, err = -1, "", "TIMEOUT"
    text = out + err; ok = any(w in text for w in want.split("|")) and ("Traceback" not in text) and (code == 0) == ("\nSAME:" in out) and ("SAME" in want or "one start" in want or "tried" in want or "\nSAME" not in out)
    return "%s %2d %s | want %s | exit %s | %s" % ("ok  " if ok else "BAD ", n, title, want, code, (err.strip().splitlines() or out.strip().splitlines())[-1][:150] if not ok or code else out.splitlines()[-3][:60])
if __name__ == "__main__":
    with cf.ThreadPoolExecutor(3) as p: rows = list(p.map(run, CASES))
    print("\n".join(rows)); bad = sum(r.startswith("BAD") for r in rows); print(len(rows), "cases,", bad, "bad"); sys.exit(bad > 0)
