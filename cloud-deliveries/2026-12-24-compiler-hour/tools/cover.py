"""Compile and compare every start of a list, both observers. One JSON row per start. argv: listfile out part parts"""
import importlib.util, json, pathlib, sys, time, shutil, subprocess, io, contextlib, re, os
S = pathlib.Path(os.environ["S"]); T = S / "full"
spec = importlib.util.spec_from_file_location("lc", T / "compiler/linux-compile.py"); lc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
import resource
soft, hard = resource.getrlimit(resource.RLIMIT_STACK)
names = [l.rstrip("\n").split("\t") for l in open(sys.argv[1])]; part, parts = int(sys.argv[3]), int(sys.argv[4])
out = open(sys.argv[2] + ".%d" % part, "w"); ev = S / "ev/evaluator"
fault = os.environ.get("FAULT")
for i, (name, path) in enumerate(names):
    if i % parts != part: continue
    raw = pathlib.Path(path).read_bytes(); row = {"name": name}; f = S / "work" / ("c%d-%d" % (part, i)); f.parent.mkdir(exist_ok=True)
    try: d = json.loads(raw); row["profile"] = d["context"]["descriptors"]["profile"]; row["edition"] = d["context"]["descriptors"].get("edition")
    except Exception as e: row["profile"] = "unread"
    t = time.time()
    try:
        row["calls"] = lc.build(raw, f); row["build"] = round(time.time() - t, 2)
        if fault: subprocess.run(["true"])
    except Exception as e: row["not"] = type(e).__name__ + ": " + str(e)[:300]
    for obs in ("ordinary", "linked-exact"):
        try: a = lc.evaluator(ev, raw, obs)
        except Exception: a = lc.Side([str(ev), 'x/x', obs, 'program-stdin', str(len(raw))], raw)
        if "not" in row:
            while a.open: a.read()
            a.end(False, time.time() + 60); row[obs] = ["no program", a.exit, a.size, a.ending, a.said.decode(errors="replace")[:160]]; continue
        b = lc.compiled(f, raw, obs); word, at = lc.compare(a, b, 300)
        row[obs] = [word, at, a.exit, b.exit, a.ending, b.ending, a.said.decode(errors="replace")[:160], b.said.decode(errors="replace")[:160]]
    shutil.rmtree(f, ignore_errors=True); out.write(json.dumps(row, ensure_ascii=False) + "\n"); out.flush()
