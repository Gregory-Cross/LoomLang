"""speed.py ROUNDS : CPU time of programs that were compiled before too, three trees in turn (t without the patch, p with it, fin mended), -O2. The least and the middle of the rounds."""
import json, os, resource, statistics, subprocess, sys, time, types
S = os.environ["S"]; which = sys.argv[1]
if which != "run":
    T = f"{S}/{which}"; os.environ.update(LOOM_TREE=T, LOOM_WORK=f"{S}/speed-{which}"); os.makedirs(f"{S}/speed-{which}", exist_ok=True)
    sys.path[:0] = [os.environ["LOOM_SHIM"], T+"/compiler/m2/development"]
    m = types.ModuleType("launcher"); m.LIMIT = 8000000; sys.modules["launcher"] = m; subprocess.CREATE_NO_WINDOW = 0
    import both, a1_rules, a1_emit
    out = {}
    for n in ("long-loop", "thousand-loop", "thousand-last", "deep-62", "one-rule"):
        d = a1_rules.STARTS[n]; out[n] = str(both.image(d, "production")); open(f"{S}/speed-{which}/{n}.offer", "wb").write(a1_emit.prepare(both.a1_emit.written(d), "ordinary")[1])
    json.dump(out, open(f"{S}/speed-{which}/images.json", "w"))
else:
    trees = ("t", "p", "fin"); im = {t: json.load(open(f"{S}/speed-{t}/images.json")) for t in trees}
    for n in im["t"]:
        got, sums = {t: [] for t in trees}, set()
        for i in range(int(sys.argv[2])):
            for t in trees[i % 3:] + trees[:i % 3]:
                rr, rw = os.pipe(); offer = open(f"{S}/speed-{t}/{n}.offer", "rb").read()
                a = resource.getrusage(resource.RUSAGE_CHILDREN)
                for _ in range(5): r = subprocess.run([im[t][n]], input=offer, capture_output=True, pass_fds=(rw,), env={"LOOM_M1_READY": str(rw)})
                b = resource.getrusage(resource.RUSAGE_CHILDREN); got[t].append(((b.ru_utime+b.ru_stime)-(a.ru_utime+a.ru_stime))/5*1000); os.close(rr); os.close(rw); sums.add((r.returncode, hash(r.stdout)))
        print(n, "bytes", len(r.stdout), "one record" if len(sums) == 1 and r.returncode == 0 else f"DIFFERENT {[s[0] for s in sums]}", {t: (round(min(v), 2), round(statistics.median(v), 2)) for t, v in got.items()}, "ms CPU")
