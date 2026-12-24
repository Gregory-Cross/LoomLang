"""same.py OLD NEW PROFILE...: do two trees make the same C text for every start of these profiles in the repository, and the same runtime object code
(gcc and mingw, -O0 and -O2)? One JSON line."""
import hashlib, json, os, subprocess, sys, tempfile
from pathlib import Path
import sizes
if sys.argv[1] == "--worker":
    sys.path[:0] = [sys.argv[2] + "/compiler/m2/machine"]
    import a1_bundle, a1_emit
    for line in sys.stdin:
        try:
            u, m = a1_bundle.bundle(a1_emit.encode(json.loads(line)), "production", None, 0)
            m.pop("sources", None)
            print(json.dumps([hashlib.sha256(u["program.c"]).hexdigest(), hashlib.sha256(json.dumps(m, sort_keys=True, default=str).encode()).hexdigest(), "a1_hand(" in u["program.c"].decode()]), flush=True)
        except (Exception, SystemExit) as e:
            print(json.dumps(["no: " + str(e)[:80], "", False]), flush=True)
    sys.exit()
old, new, profiles = sys.argv[1], sys.argv[2], sys.argv[3:]
docs = [v[1] for v in sizes.documents(Path(old)).values() if type(v[1]["context"]) is dict and type(v[1]["context"].get("descriptors")) is dict and v[1]["context"]["descriptors"].get("profile") in profiles]
text = "".join(json.dumps(d) + "\n" for d in docs)
ps = [subprocess.Popen([sys.executable, "-B", __file__, "--worker", t], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) for t in (old, new)]
import concurrent.futures as cf
with cf.ThreadPoolExecutor(2) as pool:
    a, b = [[json.loads(x) for x in o.splitlines()] for o, _ in pool.map(lambda p: p.communicate(text), ps)]
sys.path[:0] = [old + "/compiler/m2/machine"]
objects = {}
example = next(d for d, x in zip(docs, a) if not x[0].startswith("no"))
for name, tree in (("old", old), ("new", new)):
    code = "import sys,json; sys.path[:0]=[sys.argv[1]+'/compiler/m2/machine']; import a1_bundle,a1_emit; from pathlib import Path\nu,_=a1_bundle.bundle(a1_emit.encode(json.load(sys.stdin)),'production',None,0)\nfor n,b in u.items(): Path(sys.argv[2],n).write_bytes(b)"
    for gcc in ("gcc", "x86_64-w64-mingw32-gcc"):
        for level in ("-O0", "-O2"):
            with tempfile.TemporaryDirectory(dir=os.environ["WORK"]) as t:
                subprocess.run([sys.executable, "-B", "-c", code, tree, t], input=json.dumps(example), text=True, check=True)
                for c in sorted(x for x in os.listdir(t) if x.endswith(".c")):
                    more = ["-isystem", tree + "/compiler/m2/editions/E3/tests/linux"] if gcc == "gcc" else []
                    subprocess.run([gcc, "-std=c11", level, *more, "-S", c, "-o", c + ".s"], cwd=t, check=True, capture_output=True)
                    objects.setdefault((c, gcc, level), []).append(hashlib.sha256(Path(t, c + ".s").read_bytes()).hexdigest())
print(json.dumps(dict(profiles=profiles, starts=len(docs), built=sum(not x[0].startswith("no") for x in a), same_text=sum(x[0] == y[0] for x, y in zip(a, b)), same_manifest=sum(x[1] == y[1] for x, y in zip(a, b)), other_text_that_hands_over=sum(x[0] != y[0] and y[2] for x, y in zip(a, b)),
      other_text_without=sum(x[0] != y[0] and not y[2] for x, y in zip(a, b)), assembly_same=sum(x[0] == x[1] for x in objects.values()), assembly_other=[" ".join(k) for k, x in objects.items() if x[0] != x[1]])))
