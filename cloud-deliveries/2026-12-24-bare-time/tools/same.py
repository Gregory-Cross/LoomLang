"""Programs with their record, of several builds: is every byte, the exit and every word on standard error the same, and the line of the live counts? argv: list, part, parts, first build, others"""
import collections, hashlib, os, pathlib, subprocess, sys, tempfile; sys.path.insert(0, str(pathlib.Path(__file__).parent)); import run as R
part, parts = int(sys.argv[2]), int(sys.argv[3]); first, others = sys.argv[4], sys.argv[5:]; seen = collections.Counter(); size = 0
def go(p, offer):
    r, w = os.pipe(); lr, lw = os.pipe(); f = tempfile.TemporaryFile(); f.write(offer); f.seek(0)
    q = subprocess.Popen([str(p)], stdin=f, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={"LOOM_M1_READY": str(w), "LOOM_M2_LIVE": str(lw), "LOOM_M2_CHALLENGE": "0" * 32}, pass_fds=(w, lw)); os.close(w); os.close(lw); h = hashlib.sha256(); n = 0
    while b := q.stdout.read(1 << 20): h.update(b); n += len(b)
    e = q.stderr.read(); q.wait(); os.close(r); live = os.read(lr, 8192); os.close(lr); seen["live line" if live.endswith(b"}\n") else "NO LIVE LINE"] += 1; return q.returncode, h.hexdigest(), n, e, live
for i, (n, p) in enumerate(R.rows(sys.argv[1])):
    if i % parts != part: continue
    f = n.replace("/", "+"); made = [(R.S/"exe"/b/f/"program").exists() for b in (first, *others)]
    if len(set(made)) > 1: seen["MADE IN ONE BUILD ONLY"] += 1; print("ONLY", n, made); continue
    if not made[0]: seen["not compiled"] += 1; continue
    for obs in ("ordinary", "linked-exact"):
        a = go(R.S/"exe"/first/f/"program", R.offer(p, obs)); seen["runs"] += 1; seen["exit %d" % a[0]] += 1; size += a[2]
        for b in others:
            x = go(R.S/"exe"/b/f/"program", R.offer(p, obs)); ok = x == a; seen[b + (" same" if ok else " DIFFERENT")] += 1
            if not ok: print("DIFFERENT", b, n, obs, a[0], x[0], a[2], x[2], x[3][:90])
print(part, size, dict(seen))
