"""argv: out.json. One at a time on processor 3: wall and processor seconds (writer alone), record thrown away or sent to a reader that counts."""
import json, os, subprocess, sys, time, tempfile, statistics; S = os.environ["S"]; sys.path.insert(0, S + "/d/2026-12-24-bare-time/tools"); import run as R
off = R.offer(S + "/long/20-42.json"); mine = open("L42.cmd").read().split(); res = {}
def go(name, cmd, given, sink, reader=None):
    r, w = os.pipe(); f = tempfile.TemporaryFile(); f.write(given or b""); f.seek(0); q = None
    out = subprocess.DEVNULL
    if reader: q = subprocess.Popen(["taskset", "-c", "2"] + reader, stdin=subprocess.PIPE, stdout=subprocess.PIPE); out = q.stdin
    t = time.perf_counter(); p = subprocess.Popen(["taskset", "-c", "3"] + cmd, stdin=f, stdout=out, stderr=subprocess.DEVNULL, env={**os.environ, "LOOM_M1_READY": str(w)}, pass_fds=(w,))
    if q: q.stdin.close()
    _, _, ru = os.wait4(p.pid, 0); said = q.stdout.read().decode().strip()[:70] if q else ""; q and q.wait(); t = time.perf_counter() - t; os.close(r); os.close(w)
    res.setdefault(name + " > " + sink, []).append((round(t, 2), round(ru.ru_utime + ru.ru_stime, 2), said)); json.dump(res, open(sys.argv[1], "w"), indent=0)
for k in range(5):
    go("template", mine, None, "null"); go("template", mine, None, "count", ["./count"]); go("copy", ["./copy", "2617678", "2402"], None, "null"); go("copy", ["./copy", "2617678", "2402"], None, "count", ["./count"])
    if k < 3:
        for b in ("rec2", "once"): go(b, [S + "/exe/%s/20-42/program" % b], off, "null"); 
    if k < 1:
        for b in ("rec2", "once"): go(b, [S + "/exe/%s/20-42/program" % b], off, "count", ["./count"])
        go("template", mine, None, "sha256", ["sha256sum"]); go("template", mine, None, "gzip-1", ["sh", "-c", "gzip -1 | wc -c"])
for n, v in res.items(): print(n, "wall least %.2f median %.2f | processor least %.2f median %.2f | %d runs" % (min(x[0] for x in v), statistics.median(x[0] for x in v), min(x[1] for x in v), statistics.median(x[1] for x in v), len(v)), v[0][2])
