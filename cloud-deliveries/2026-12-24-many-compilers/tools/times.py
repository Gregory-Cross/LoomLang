#!/usr/bin/env python3
"""python3 times.py TREE EVALUATOR LONG_FOLDER WORK_NEW CONFIG...: five long runs, compiled and run one after the other on a quiet machine.
Compiling is the whole way of linux-compile.py (measure, then all units and the link, one gcc call). Running: the least of three, processor seconds, the record goes to
a pipe that a reader digests. The digest is held against the evaluator's."""
import hashlib, json, os, pathlib, re, resource, subprocess, sys, time
sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0)
T, EV, F, W = map(lambda p: pathlib.Path(p).resolve(), sys.argv[1:5]); W.mkdir(); sys.path.insert(0, str(T / "compiler/m2/machine")); import a1_bundle, a1_emit
SHIM = str(T / "compiler/m2/editions/E3/tests/linux")
def run(command, given, env={}, fds=()):
    b, h = resource.getrusage(resource.RUSAGE_CHILDREN), hashlib.sha256(); (W / "in").write_bytes(given)
    p = subprocess.Popen(command, stdin=open(W / "in", "rb"), stdout=subprocess.PIPE, env=env, pass_fds=fds)
    while x := p.stdout.read(1 << 20): h.update(x)
    code = p.wait(); a = resource.getrusage(resource.RUSAGE_CHILDREN); return a.ru_utime + a.ru_stime - b.ru_utime - b.ru_stime, h.hexdigest(), code
names = [x["name"] for x in json.loads((F / "PLAN.json").read_text())]; raws = {n: (F / "starts" / (n + ".json")).read_bytes() for n in names}; want = {}; row = {}
for n in names:
    d = json.loads(raws[n]); s, want[n], c = run([str(EV), d["batch"] + "/" + d["start"], "ordinary", "program-stdin", str(len(raws[n]))], raws[n]); row[n] = round(s, 2)
print(json.dumps(["evaluator", None, row]), flush=True)
for config in sys.argv[5:]:
    cc, *flags = config.split(","); extra = [f for f in flags if f != "+plain"]; row = {}; spent = {}
    opts = ["-std=c11", *extra, *([] if "+plain" in flags else ["-fno-inline", "-fno-lto"]), "-Wall", "-Wextra", "-isystem", SHIM]
    for n in names:
        d = W / (config.replace(",", "_").replace("/", "-") + "-" + n); d.mkdir(); t = time.time()
        units, _ = a1_bundle.bundle(raws[n], "production", None, 0); called = a1_bundle.generated(raws[n])
        for k, b in units.items(): (d / k).write_bytes(b)
        frames = None
        if cc not in ("tcc", "chibicc"):
            subprocess.run([cc, *opts, "-fstack-usage", "-c", "program.c", "-o", "program.o"], cwd=d, check=True, capture_output=True)
            su = re.findall(r"(?m)^\S+:([\w.]+)\t(\d+)\t", (d / "program.su").read_text()); frames = {f: sum(int(s) + 8 for g, s in su if g.split(".")[0] == f) or 1 for f in called}
        units, _ = a1_bundle.finish(raws[n], "production", None, frames or dict.fromkeys(called, 2000), 0)
        for k, b in units.items(): (d / k).write_bytes(b)
        subprocess.run([cc, *opts, *sorted(k for k in units if k.endswith(".c")), "-o", "program"], cwd=d, check=True, capture_output=True); spent[n] = round(time.time() - t, 2)
        offer = a1_emit.prepare(raws[n], "ordinary")[1]; best = []
        for _ in range(3):
            f = os.open("/dev/null", os.O_WRONLY); s, sha, code = run([str(d / "program")], offer, {"LOOM_M1_READY": str(f)}, (f,)); os.close(f)
            best.append(s); assert sha == want[n] and code == 0, (config, n, code)
        row[n] = round(min(best), 2)
    print(json.dumps([config, spent, row]), flush=True)
