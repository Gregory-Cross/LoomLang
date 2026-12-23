"""compare.py EVALUATOR STARTS PREDICTED : whole records, both observers, byte for byte"""
import json, subprocess, sys
want = {}
for l in open(sys.argv[3], encoding="utf-8"): x = json.loads(l); want.setdefault((x["start"], x["observer"]), []).append(l)
bad = n = 0
for l in open(sys.argv[2], encoding="utf-8"):
    s = json.loads(l); doc = l.rstrip("\n").encode()
    for ob in ("ordinary", "linked-exact"):
        r = subprocess.run([sys.argv[1], s["batch"] + "/" + s["start"], ob, "program-stdin", str(len(doc))], input=doc, capture_output=True, timeout=30)
        got = r.stdout.decode().splitlines(True); w = want.pop((s["start"], ob)); n += 1
        if got != w or r.returncode:
            bad += 1; print("DIFFERENT", s["start"], ob, "exit", r.returncode, r.stderr.decode()[:300])
            for a, b in zip(got, w):
                if a != b:
                    A, B = json.loads(a), json.loads(b)
                    for k in sorted(set(A) | set(B)):
                        if A.get(k) != B.get(k): print("  ", k, "\n    evaluator", str(A.get(k))[:600], "\n    predicted", str(B.get(k))[:600])
                    break
print(n, "records,", bad, "different,", len(want), "not asked for"); sys.exit(bool(bad or want))
