"""Run the programs of two trees on the same start: standard output, exit, standard error and the live record must be the same bytes.
argv: KIND CC PART PARTS FIRST OTHER. In a program of editions 1 and 2 the file itself must be the same."""
import collections, hashlib, json, os, pathlib, subprocess, sys, tempfile, threading
sys.dont_write_bytecode = True
S = pathlib.Path(os.environ["S"]); sys.path.insert(0, str(S/"full/compiler/m2/machine")); import a1_emit
if __name__ == "__main__": kind, cc, part, parts, one, two = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
def run(p, offer):
    r, w = os.pipe(); lr, lw = os.pipe(); e = tempfile.TemporaryFile(); f = tempfile.TemporaryFile(); f.write(offer); f.seek(0)
    q = subprocess.Popen([str(p)], stdin=f, stdout=subprocess.PIPE, stderr=e, env={"LOOM_M1_READY": str(w), "LOOM_M2_LIVE": str(lw), "LOOM_M2_CHALLENGE": "0" * 32}, pass_fds=(w, lw)); os.close(w); os.close(lw)
    h = hashlib.sha256(); k = 0
    while b := os.read(q.stdout.fileno(), 1 << 20): h.update(b); k += len(b)
    q.wait(); q.stdout.close(); live = os.read(lr, 8192); os.close(r); os.close(lr); e.seek(0)
    return q.returncode, h.hexdigest(), e.read(), live, k
if __name__ == "__main__":
    n = size = files = 0; ends = collections.Counter(); bad = []; nots = [0, 0]; lone = []
    for i, l in enumerate(open(S/"starts"/(kind + ".tsv"))):
        name, path = l.rstrip("\n").split("\t")
        if i % parts != part: continue
        a, b = (S/"exe"/("%s-%s-%s" % (t, cc, kind))/str(i) for t in (one, two))
        x, y = (a/"program").exists(), (b/"program").exists(); nots[0] += not x; nots[1] += not y
        if x != y: lone.append(name)
        if not (x and y): continue
        files += (a/"program").read_bytes() == (b/"program").read_bytes()
        for obs in ("ordinary", "linked-exact"):
            offer = a1_emit.prepare(pathlib.Path(path).read_bytes(), obs)[1]; u, v = run(a/"program", offer), run(b/"program", offer); n += 1; size += u[4]; ends[u[0]] += 1
            if not u[3].endswith(b"}\n"): bad.append((name, obs, "no live record"))
            if u != v: bad.append((name, obs, u[0], v[0], u[4], v[4], u[2][:90], v[2][:90]))
    print(json.dumps(dict(kind=kind, cc=cc, runs=n, bytes=size, exits=dict(ends), not_compiled=nots, only_one_compiles=lone, same_file=files, different=len(bad))), flush=True)
    for b in bad[:9]: print("DIFFERENT", b)
