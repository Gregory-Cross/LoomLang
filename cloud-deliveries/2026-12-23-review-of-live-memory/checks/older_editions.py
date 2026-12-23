"""Editions 1 to 3: exit code, records and messages before and after the patch.  older_editions.py BASE NEW REPO FROM COUNT"""
import collections, glob, json, random, subprocess, sys
from drawn import Draw, document
from runner import text
base, new, repo, first, count = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
def go(image, args, data=None):
    p = subprocess.run([image, *args], input=data, capture_output=True, timeout=60); return p.returncode, p.stdout, p.stderr
n = collections.Counter(); bad = 0
def both(tag, args, data=None):
    global bad
    a, b = go(base, args, data), go(new, args, data); n[tag, a[0]] += 1
    if a != b: bad += 1; print("DIFFERENT", tag, args[:2])
if first == 0:
    for f in sorted(glob.glob(repo + "/reference/ocaml/*-program-starts.json")) + sorted(glob.glob(repo + "/compiler/m2/editions/**/*.json", recursive=True)):
        try: ds = json.load(open(f, encoding="utf-8"))
        except ValueError: continue
        ds = ds if isinstance(ds, list) else ds.get("starts", [ds]) if isinstance(ds, dict) else []
        for d in ds:
            if not (isinstance(d, dict) and "program" in d and "start" in d and "grant" in d): continue
            key = d.get("fixture_key") or "%s/%s" % (d["batch"], d["start"])
            if "reading" in d: key += "/" + d["reading"]
            data = text(d); prof = d["context"].get("descriptors", {}).get("profile", "?") if isinstance(d.get("context"), dict) else "?"
            for o in ("ordinary", "linked-exact"): both("committed start, " + str(prof), [key, o, "program-stdin", str(len(data))], data)
for seed in range(first, first + count):
    r = random.Random(seed * 7 + 1); body = Draw(seed).document
    for prof in ("a3b-pair", "a3a-pair", "a3b-pair with L"):
        g = dict(W=r.choice([50, 300]), C=r.choice([5, 40, 500]))
        if prof.endswith("L"): g["L"] = 9
        s = None
        if r.random() < .3: s = {"selection": ["main", r.choice(list(body["program"]["definitions"]["main"]["sites"]) + ["entry"]), 1], "after": r.choice(["before-quote", "hold", "commit"]), "cause": "x"}
        data = text(document(body, g, s, profile=prof.split()[0])); both("drawn, " + prof, ["E3/S", r.choice(["ordinary", "linked-exact"]), "program-stdin", str(len(data))], data)
print(json.dumps({"%s, exit %d" % k: v for k, v in sorted(n.items())}, indent=0), "different:", bad); sys.exit(bool(bad))
