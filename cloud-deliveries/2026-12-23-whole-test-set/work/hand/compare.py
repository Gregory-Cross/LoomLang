"""compare.py PROGRAM: runs the four starts and compares with by-page.jsonl, written before from the page alone."""
import json, subprocess, sys
from pathlib import Path
H = Path(__file__).resolve().parent
bad = 0
for line in open(H / "by-page.jsonl", encoding="utf-8"):
    name, observer, want = json.loads(line)
    raw = (H / "starts" / (name + ".json")).read_bytes()[:-1]
    d = json.loads(raw)
    p = subprocess.run([str(Path(sys.argv[1]).resolve()), "%s/%s" % (d["batch"], d["start"]), observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=20)
    got = p.stdout.decode()
    print("%-14s %-12s exit %d, %s" % (name, observer, p.returncode, "equal byte for byte" if got == want else "DIFFERENT"))
    bad += got != want
    if got != want:
        print("   ", p.stderr.decode()[:300])
        def walk(a, b, way):
            if type(a) is type(b) is dict:
                for k in sorted(a.keys() | b.keys()):
                    if k not in a: print("    page lacks", way + "/" + k, json.dumps(b[k])[:120])
                    elif k not in b: print("    page has", way + "/" + k, json.dumps(a[k])[:120])
                    else: walk(a[k], b[k], way + "/" + k)
            elif type(a) is type(b) is list and len(a) == len(b):
                for i, (x, y) in enumerate(zip(a, b)): walk(x, y, way + "/%d" % i)
            elif a != b: print("    page", way, json.dumps(a)[:120], "evaluator", json.dumps(b)[:120])
        A, B = want.splitlines(), got.splitlines()
        if len(A) != len(B): print("    lines", len(A), len(B))
        for i, (x, y) in enumerate(zip(A, B), 1): walk(json.loads(x), json.loads(y), "line %d " % i)
sys.exit(bad > 0)
