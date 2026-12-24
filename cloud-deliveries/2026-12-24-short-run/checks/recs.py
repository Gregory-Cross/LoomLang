"""The compiled programs with their record, of several trees: is every byte the same, and the exit? argv: part, parts, first folder, other folders"""
import hashlib, os, pathlib, subprocess, sys, tempfile
S = pathlib.Path(os.environ["S"]); sys.path.insert(0, str(S/"full/compiler/m2/machine")); import a1_emit
part, parts = int(sys.argv[1]), int(sys.argv[2]); n = bad = size = 0; ends = {}
def run(p, offer):
    r, w = os.pipe(); f = tempfile.TemporaryFile(); f.write(offer); f.seek(0); q = subprocess.Popen([str(p)], stdin=f, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={"LOOM_M1_READY": str(w)}, pass_fds=(w,)); os.close(w); h = hashlib.sha256(); k = 0
    while b := q.stdout.read(1 << 20): h.update(b); k += len(b)
    e = q.stderr.read(); q.wait(); os.close(r); return q.returncode, h.hexdigest(), e, k
for i, l in enumerate(open(os.environ.get("LIST") or S/"starts/list.tsv")):
    name, path = l.rstrip("\n").split("\t")
    if i % parts != part or (S/sys.argv[3]/str(i)/"not").exists(): continue
    for obs in ("ordinary", "linked-exact"):
        offer = a1_emit.prepare(pathlib.Path(path).read_bytes(), obs)[1]; a = run(S/sys.argv[3]/str(i)/"program", offer); n += 1; size += a[3]; ends[a[0]] = ends.get(a[0], 0) + 1
        for other in sys.argv[4:]:
            b = run(S/other/str(i)/"program", offer)
            if a != b: bad += 1; print("DIFFERENT", other, name, obs, a[0], b[0], a[3], b[3], b[2][:80])
print("part", part, "runs", n, "bytes", size, "exits", ends, "different", bad)
