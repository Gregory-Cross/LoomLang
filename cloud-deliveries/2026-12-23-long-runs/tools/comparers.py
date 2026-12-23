"""comparers.py launcher|stream KIND SIZE : what the project's own readers do with a long record. Neither runs whole here, since both want Windows:
launcher takes the class Drainer from machine/launcher.py as it stands and lets it read the compiled record; stream takes Session, Reader, Ending
and compare_rows from development/stream_compare.py as they stand and gives them the pipes of the two processes. Not run: the launcher, its
checks of the image, and evidence()."""
import ast, json, os, resource, subprocess, sys, threading, time
from pathlib import Path
import long_programs as P, rig
M2 = Path(os.environ["LOOM_REPO"]) / "compiler/m2"
part, kind, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
data = P.raw(P.make(kind, n))
path = rig.image(data)


def started(which):
    if which == "evaluator":
        p = subprocess.Popen([os.environ["LOOM_EVALUATOR"], rig.key(data), "ordinary", "program-stdin", str(len(data))], env={}, stdin=-1, stdout=-1, stderr=subprocess.DEVNULL, bufsize=0)
        b = data
    else:
        w = os.open("/dev/null", os.O_WRONLY)
        p = subprocess.Popen([path], env=dict(LOOM_M1_READY=str(w), LOOM_M2_LIVE=str(w), LOOM_M2_CHALLENGE="0" * 32), stdin=-1, stdout=-1, stderr=subprocess.DEVNULL, bufsize=0, pass_fds=(w,))
        b = rig.a1_emit.prepare(data, "ordinary")[1]

    def feed():
        try:
            with p.stdin as s:
                v = memoryview(b)
                while v:
                    v = v[s.write(v[:65536]):]
        except BrokenPipeError:
            pass
    threading.Thread(target=feed, daemon=True).start()
    return p


t = time.monotonic()
if part == "launcher":
    sys.path[:0] = [str(M2.parent / "m1/machine")]
    from frontier import GateError, frontier
    tree = ast.parse((M2 / "machine/launcher.py").read_text())
    tree.body = [b for b in tree.body if isinstance(b, ast.ClassDef) and b.name == "Drainer" or isinstance(b, ast.Assign) and b.targets[0].id == "LIMIT"]
    exec(compile(tree, "launcher.py", "exec"))
    p = started("compiled")
    d = Drainer(p.stdout, limit=int(sys.argv[4]) if len(sys.argv) > 4 else None)
    d.start(); d.join()
    p.kill()
    print(kind, n, "Drainer kept", len(d.data), "of", d.n, "read; end seen", d.eof, "; failure", d.failure and d.failure.record, "; events in it", max(0, d.data.count(b"\n") - 1), "; %.1f s" % (time.monotonic() - t))
else:
    sys.path[:0] = [str(M2 / "development"), str(M2), str(M2 / "machine"), str(M2.parent / "m1/machine")]
    import stream_compare as C
    from a1_emit import E3_PROFILES, DEPTH
    C.E3_PROFILES, C.DEPTH = E3_PROFILES, DEPTH
    s = C.Session(600, 4 * 10**9, 8_000_000)
    ps = [started("evaluator"), started("compiled")]
    for k, p in enumerate(ps):
        s.reader(p.stdout, k).start()
    ending, result, busy = C.Ending(json.loads(data, parse_int=str), "ordinary"), dict(first=None), []
    ok = C.compare_rows(s, result, ending, lambda side: True)
    use = resource.getrusage(resource.RUSAGE_SELF)
    print(kind, n, "compare_rows", ok, "ends in a result", ending.result, "events", ending.events, "bytes", s.compared, "; %.1f s in all, %.1f s of processor in the comparer, its memory %d KB" % (time.monotonic() - t, use.ru_utime + use.ru_stime, use.ru_maxrss))
