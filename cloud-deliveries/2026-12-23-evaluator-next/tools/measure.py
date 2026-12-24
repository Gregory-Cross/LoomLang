"""Seconds (the lowest of ROUNDS, images taking turns) and the largest memory of an evaluator. Linux.
    python3 -B measure.py ROUNDS NAME:SIZE[,NAME:SIZE...] IMAGE..."""
import hashlib, json, os, subprocess, sys, tempfile, threading
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import programs                       # noqa: E402

ONE = r"""
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>
/* Linux counts the memory that a process had before its exec as the program's. So a program this small starts it. */
int main(int n, char **a) {
    int status; struct rusage u; pid_t p; (void)n; p = fork();
    if (!p) { close(atoi(a[1])); execv(a[2], a + 2); _exit(127); }
    close(0); close(1);
    if (p < 0 || wait4(p, &status, 0, &u) < 0) return 1;
    dprintf(atoi(a[1]), "%d %ld %ld", status, u.ru_maxrss, (u.ru_utime.tv_sec + u.ru_stime.tv_sec) * 1000000L + u.ru_utime.tv_usec + u.ru_stime.tv_usec);
    return 0;
}
"""


def starter(folder):
    one = os.path.join(folder, "one")
    subprocess.run(["gcc", "-O1", "-static", "-x", "c", "-", "-o", one], input=ONE.encode(), check=True)
    return one


def measured(one, argv, data):
    """exit, KB, processor seconds, bytes of the record, its digest, the start of standard error"""
    r, w = os.pipe()
    p = subprocess.Popen([one, str(w), *argv], stdin=-1, stdout=-1, stderr=-1, env={}, pass_fds=(w,))
    os.close(w); said, h, n = [], hashlib.sha256(), 0
    threading.Thread(target=lambda: (p.stdin.write(data), p.stdin.close()), daemon=True).start()
    e = threading.Thread(target=lambda: said.append(p.stderr.read()), daemon=True); e.start()
    while b := p.stdout.read(1 << 20):
        h.update(b); n += len(b)
    p.wait(); e.join()
    with os.fdopen(r) as f:
        status, kb, us = map(int, f.read().split())
    return os.waitstatus_to_exitcode(status), kb, us / 1e6, n, h.hexdigest(), said[0][:300]


def evaluated(one, image, start, observer="ordinary"):
    data = json.dumps(start).encode()
    return measured(one, [os.path.abspath(image), start["batch"] + "/" + start["start"], observer, "program-stdin", str(len(data))], data)


if __name__ == "__main__":
    rounds, images = int(sys.argv[1]), sys.argv[3:]
    with tempfile.TemporaryDirectory() as folder:
        one = starter(folder)
        for item in sys.argv[2].split(","):
            name, size = item.split(":"); start = programs.program(name, int(size)); got = {i: [] for i in images}
            for _ in range(rounds):
                for i in images:
                    got[i].append(evaluated(one, i, start))
            same = len({(g[0], g[3], g[4], g[5]) for v in got.values() for g in v}) == 1
            print("%s  exit %d, record %d bytes, %s" % (item, got[images[0]][0][0], got[images[0]][0][3], "all equal" if same else "DIFFERENT"))
            for i in images:
                print("   %-28s %8.3f s %8.1f MB" % (Path(i).parent.name, min(g[2] for g in got[i]), max(g[1] for g in got[i]) / 1024), flush=True)
