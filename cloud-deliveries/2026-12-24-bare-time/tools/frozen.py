"""Programs with their record against edition 4's frozen answers (expected.tsv): exit, bytes, SHA-256. argv: build"""
import collections, hashlib, json, sys, pathlib, subprocess, os; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import run as R
want = {tuple(l.split("\t")[:2]): l.rstrip("\n").split("\t")[2:] for l in open(R.S/"note/compiler/m2/editions/E4/tests/expected.tsv")}; seen = collections.Counter()
for l, (n, p) in zip(open(R.S/"note/compiler/m2/editions/E4/tests/SET.tsv").read().split("\n")[1:], R.rows("e4.tsv")):
    name = l.split("\t")[0]; prog = R.S/"exe"/sys.argv[1]/n.replace("/", "+")/"program"
    if not prog.exists(): seen["not compiled"] += 1; continue
    for obs in ("ordinary", "linked-exact"):
        r, w = os.pipe(); q = subprocess.run([str(prog)], input=R.offer(p, obs), capture_output=True, env={"LOOM_M1_READY": str(w)}, pass_fds=(w,)); os.close(r); os.close(w)
        got = [str(q.returncode), str(len(q.stdout)), hashlib.sha256(q.stdout).hexdigest()]; k = "exit %s frozen, " % want[name, obs][0] + ("same" if got == want[name, obs] or (got[0] == want[name, obs][0] == "2" and not q.stdout) else "other: exit " + got[0]); seen[k] += 1
print(dict(seen))
