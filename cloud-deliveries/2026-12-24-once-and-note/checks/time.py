"""One program at a time, the whole process, its output thrown away, the trees in turn. argv: ROUNDS PATTERN CC TREES(a,b)  Adds to t/time-CC.json"""
import json, os, pathlib, re, subprocess, sys, tempfile
S = pathlib.Path(os.environ["S"]); sys.path.insert(0, str(S/"full/compiler/m2/machine")); import a1_emit
out = S/("t/time-%s.json" % sys.argv[3]); res = json.loads(out.read_text()) if out.exists() else {}
for _ in range(int(sys.argv[1])):
    for i, l in enumerate(open(S/"starts/long.tsv")):
        name, path = l.rstrip("\n").split("\t")
        if not re.fullmatch(sys.argv[2], name): continue
        offer = a1_emit.prepare(pathlib.Path(path).read_bytes(), "ordinary")[1]
        for t in sys.argv[4].split(","):
            r, w = os.pipe(); f = tempfile.TemporaryFile(); f.write(offer); f.seek(0); m = str(S/("t/m-%d" % os.getpid()))
            subprocess.run([str(S/"t/meter"), m, str(S/"exe"/("%s-%s-long" % (t, sys.argv[3]))/str(i)/"program")], stdin=f, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env={"LOOM_M1_READY": str(w)}, pass_fds=(w,)); os.close(r); os.close(w)
            res.setdefault(name, {}).setdefault(t, []).append([float(x) for x in open(m).read().split()])
out.write_text(json.dumps(res))
