"""send.py EVALUATOR : the output breaks off at a chosen byte (file size limit), in 60 random programs with paid divisions. The run must end with
exit 3 and what was sent must be a prefix of the whole record; exit 5 would be an internal fault while letting go."""
import collections, json, random, resource, signal, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from cross import make, ask
ev = sys.argv[1]; jobs = []; n = 0
while len(jobs) < 60 * 12:
    n += 1; rnd = random.Random("send/%d" % n)
    try: d = make(rnd, n, False)
    except IndexError: continue
    c, out, _ = ask(ev, d, "ordinary"); L = out.splitlines(True)
    at = [i for i, l in enumerate(L) if b'"event":"divmod"' in l and b'"phase":"Commit"' in l]
    if c or not at: continue
    s = [sum(map(len, L[:i])) for i in range(len(L) + 1)]
    cuts = {s[at[0]], s[at[0]] + 100, s[at[0] + 1] - 1, s[at[0] + 1], s[at[-1] + 1], s[-1] - 1, s[-1], *[rnd.randrange(s[-1]) for _ in range(5)]}
    jobs += [(d, out, k) for k in cuts]
def one(j):
    d, out, k = j; b = json.dumps(d, ensure_ascii=False).encode(); f = tempfile.TemporaryFile()
    def pre(): signal.signal(signal.SIGXFSZ, signal.SIG_IGN); resource.setrlimit(resource.RLIMIT_FSIZE, (k, k))
    p = subprocess.run([ev, "X/" + d["start"], "ordinary", "program-stdin", str(len(b))], input=b, stdout=f, stderr=subprocess.PIPE, preexec_fn=pre, timeout=20); f.seek(0); g = f.read()
    return "exit %d, %s, %s" % (p.returncode, "whole room" if k >= len(out) else "cut", "prefix" if out.startswith(g) else "NO PREFIX")
with ThreadPoolExecutor(4) as t: print(dict(collections.Counter(t.map(one, jobs))))
