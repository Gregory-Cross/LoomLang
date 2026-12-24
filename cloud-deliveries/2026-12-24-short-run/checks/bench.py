"""One program at a time, whole process, output thrown away, given N times in turn: seconds, processor seconds, most memory. argv: N, out, names or "all", kinds"""
import json, os, pathlib, re, statistics, subprocess, sys, tempfile, time
S = pathlib.Path(os.environ["S"]); sys.path.insert(0, str(S/"full/compiler/m2/machine")); import a1_emit
N, out = int(sys.argv[1]), sys.argv[2]; kinds = sys.argv[4].split(","); res = {}
def run(cmd, given, env=None):
    r, w = os.pipe(); f = tempfile.TemporaryFile(); f.write(given); f.seek(0); m = out + ".m"
    subprocess.run([str(S/"t/meter"), m, *cmd], stdin=f, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={"LOOM_M1_READY": str(w)} if env else None, pass_fds=(w,), check=True); os.close(w); os.close(r)
    a, b, c, d = open(m).read().split(); return float(a), float(b), int(c), int(d)
rows = [l.rstrip("\n").split("\t") for l in open(S/"starts/long.tsv")]
for k in range(N):
    for i, (name, path) in enumerate(rows):
        if sys.argv[3] != "all" and not re.search(sys.argv[3], name): continue
        raw = pathlib.Path(path).read_bytes(); d = json.loads(raw)
        for kind in kinds:
            if kind == "evaluator": x = run([str(S/"ev/evaluator"), d["batch"] + "/" + d["start"], "ordinary", "program-stdin", str(len(raw))], raw)
            else: x = run([str(S/("exe/L-" + kind)/str(i)/"program")], a1_emit.prepare(raw, "ordinary")[1], True)
            res.setdefault(name, {}).setdefault(kind, []).append(x)
            json.dump(res, open(out, "w"), indent=0)
for name, r in res.items():
    print(name.ljust(30), *("%s %.4f s (%.4f-%.4f) %.1f MB exit %s |" % (k, statistics.median(x[0] for x in v), min(x[0] for x in v), max(x[0] for x in v), statistics.median(x[2] for x in v) / 1024, {x[3] for x in v}) for k, v in r.items()))
