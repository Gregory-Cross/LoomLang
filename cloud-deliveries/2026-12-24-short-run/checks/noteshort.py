"""A program without a record, with each request for storage refused, alone or with all later ones: it must claim just what it claims in a healthy run, or nothing (exit 3)."""
import collections, importlib.util, os, pathlib, subprocess, sys, tempfile
S = pathlib.Path(os.environ["S"]); sys.dont_write_bytecode = True; so = S/"work/short/fail.so"
spec = importlib.util.spec_from_file_location("rn", S/"note/compiler/run-note.py"); rn = importlib.util.module_from_spec(spec); spec.loader.exec_module(rn); import a1_emit
def run(p, offer, env, extra=()):
    r, w = os.pipe(); f = tempfile.TemporaryFile(); f.write(offer); f.seek(0); q = subprocess.Popen([str(p)], stdin=f, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={"LOOM_M1_READY": str(w), "LD_PRELOAD": str(so), **env}, pass_fds=(w, *extra)); os.close(w); o, e = q.communicate(); os.close(r); return q.returncode, o, e
for i, l in enumerate(open(os.environ["LIST"])):
    name, path = l.rstrip("\n").split("\t"); p = S/sys.argv[1]/str(i)/"program"
    if not p.exists(): continue
    offer = a1_emit.prepare(pathlib.Path(path).read_bytes(), "ordinary")[1]; a, b = os.pipe(); good = run(p, offer, {"COUNT": str(b)}, (b,)); os.close(b); n = int(os.read(a, 99)); os.close(a); c = collections.Counter()
    for once in ({"ONCE": "1"}, {}):
        for k in range(1, n + 1, max(1, n // 200)):
            x = run(p, offer, {"FAIL_AT": str(k), **once}); end = rn.ending(x[2], x[0]); c["the same claim" if x == good else "no claim, exit %d" % x[0] if end["kind"] == "none" and not x[1] and x[0] == 3 else "BAD"] += 1
    print(name, "requests", n, dict(c))
