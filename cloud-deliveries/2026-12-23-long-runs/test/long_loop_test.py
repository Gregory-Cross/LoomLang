"""A loop that takes ten times as long must not need more memory, on either side. Linux, gcc.

    python3 -I -B long_loop_test.py REPOSITORY EVALUATOR

REPOSITORY is a tree with compiler/m2; the compiled program is built from it as compiler/m2/editions/E3/tests/run.py builds one. EVALUATOR is a build
of reference/ocaml (linux-quickstart.py). The program adds n + (n-1) + ... + 1 by a call of itself in last place. Its two starts differ in n and in
the expected sum alone, so whatever a side needs more for the longer one it keeps for turns that are over. Exit 0: PASS. 1: FAILED."""
import hashlib, importlib.util, json, os, subprocess, sys, tempfile, threading
from pathlib import Path

SHORT, LONG = 1000, 10000                       # turns; a turn has 10 events and 2 lines of its choice
MORE = {"evaluator": 1500, "compiled": 500}     # KB. The same run twice differs by some 200 and by some 20
ONE = r"""
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>
extern char **environ;
/* Linux counts the memory that a process had before its exec as the program's. So a program this small starts it. */
int main(int n, char **a) {
    int status; struct rusage u; pid_t p;
    (void)n; p = fork();
    if (!p) { close(atoi(a[1])); execve(a[2], a + 2, environ); _exit(127); }
    close(0); close(1);
    if (p < 0 || wait4(p, &status, 0, &u) < 0) return 1;
    dprintf(atoi(a[1]), "%d %ld", status, u.ru_maxrss);
    return 0;
}
"""


def start(n):
    walk = {"parameters": ["i", "s"], "root": "look", "sites": {
        "look": ["case_of", "test", "order", [[1, "done"]], "again"], "test": ["prim", "compare", ["i1", "z"]], "i1": ["local", "walk.i"], "z": ["literal", "zero"],
        "done": ["local", "walk.s"], "again": ["call", "walk", ["less", "more"]], "less": ["prim", "sub", ["i2", "o"]], "i2": ["local", "walk.i"], "o": ["literal", "one"],
        "more": ["prim", "add", ["s1", "i3"]], "s1": ["local", "walk.s"], "i3": ["local", "walk.i"]}}
    main = {"parameters": ["x"], "root": "all", "sites": {"all": ["call", "walk", ["x1", "z"]], "x1": ["local", "main.x"], "z": ["literal", "zero"]}}
    return dict(batch="kept", start="loop-%d" % n, context=dict(admission="A0", admission_map="M0", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"),
                export="b", program="P0", schedule="no-external-interruption", scope="serial-root"), pool=dict(n=n, one=1, zero=0), admissions={"input": "n"}, offered=["input"],
                grant=dict(W=10**9, C=10**9), declarations=[], program=dict(entry="main", definitions=dict(main=main, walk=walk)), selection=["main", "all", 1], builtin_pool=[])


def measured(one, argv, data, env, fds=()):
    r, w = os.pipe()
    p = subprocess.Popen([one, str(w), *argv], stdin=-1, stdout=-1, stderr=-1, env=env, pass_fds=(w, *fds), cwd="/")
    os.close(w)
    said, h, n, tail = [], hashlib.sha256(), 0, b""
    threading.Thread(target=lambda: (p.stdin.write(data), p.stdin.close()), daemon=True).start()
    e = threading.Thread(target=lambda: said.append(p.stderr.read()), daemon=True); e.start()
    while b := p.stdout.read(1 << 20):
        h.update(b); n += len(b); tail = (tail + b)[-4000:]
    p.wait(); e.join()
    with os.fdopen(r) as f:
        status, rss = map(int, f.read().split())
    return dict(exit=os.waitstatus_to_exitcode(status), kb=rss, bytes=n, sha=h.hexdigest(), tail=tail, said=said[0][:200])


def main(repository, evaluator):
    tests = Path(repository).resolve() / "compiler/m2/editions/E3/tests/run.py"
    spec = importlib.util.spec_from_file_location("e3_tests", tests)
    T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
    bad = []
    with tempfile.TemporaryDirectory() as folder:
        one = os.path.join(folder, "one")
        subprocess.run(["gcc", "-O1", "-static", "-x", "c", "-", "-o", one], input=ONE.encode(), check=True)
        os.mkdir(os.path.join(folder, "build"))
        side = T.Compiled(repository, os.path.join(folder, "build"))
        got = {"evaluator": [], "compiled": []}
        for n in (SHORT, LONG):
            d = start(n); raw = json.dumps(d).encode()
            got["evaluator"].append(measured(one, [os.path.abspath(evaluator), "kept/loop-%d" % n, "ordinary", "program-stdin", str(len(raw))], raw, {}))
            program = side.build("loop-%d" % n, d, "production", [])
            null = os.open(os.devnull, os.O_WRONLY)
            got["compiled"].append(measured(one, [str(program)], side.emit.prepare(raw, "ordinary")[1], dict(LOOM_M1_READY=str(null), LOOM_M2_LIVE=str(null), LOOM_M2_CHALLENGE="0" * 32), (null,)))
            os.close(null)
            for name, runs in got.items():
                r = runs[-1]
                if r["exit"] or r["said"] or b'"result":%d}' % (n * (n + 1) // 2) not in r["tail"]:
                    bad.append("%s, %d turns: no right end (exit %s, %r)" % (name, n, r["exit"], r["said"]))
            if got["evaluator"][-1]["sha"] != got["compiled"][-1]["sha"]:
                bad.append("%d turns: the two records differ" % n)
    for name, (a, b) in got.items():
        more = b["kb"] - a["kb"]
        print("%-9s  %d turns: %d KB, record %d bytes.  %d turns: %d KB, record %d bytes.  More: %d KB, allowed %d" % (name, SHORT, a["kb"], a["bytes"], LONG, b["kb"], b["bytes"], more, MORE[name]))
        if b["bytes"] < 9 * a["bytes"]:
            bad.append(name + ": the long run was not ten times as long")
        if more > MORE[name]:
            bad.append("%s: memory grows with the turns, by about %d bytes for each" % (name, more * 1024 // (LONG - SHORT)))
    for b in bad:
        print("FAILED", b)
    print("FAILED" if bad else "PASS")
    return bool(bad)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
