"""python3 -B same.py: the changed evaluators against the unchanged ones on the edition's test documents, both observers."""
import glob, json, subprocess, collections
from bench import S
fs = sorted(glob.glob("/home/user/LoomLang/compiler/m2/editions/E3/tests/documents/*.json")); c = collections.Counter()
def out(a, b=b""):
    p = subprocess.run(a, input=b, capture_output=True); return p.returncode, p.stdout, p.stderr
for i, f in enumerate(fs):
    b = open(f, "rb").read()
    for o in ([], ["--linked-exact"]):
        x = out([S+"rust-target/release/loom-e3", *o], b)
        end = json.loads(x[1])["end"] if x[0] in (0, 3) else "refused"
        for v in ("release", "debug"):
            c["rust", v, end, "same" if out([S+f"rust-target-try/{v}/loom-e3", *o], b) == x else "DIFFERENT"] += 1
    if i % 4 == 0:
        try: d = json.loads(b); key = d.get("fixture_key") or d["batch"]+"/"+d["start"]
        except Exception: key = "start/unread"
        for o in ("ordinary", "linked-exact"):
            x, y = (out([S+v+"/evaluator", key, o, "program-stdin", str(len(b))], b) for v in ("ocaml-main", "ocaml-patched"))
            c["ocaml", "exit", x[0], "same" if x == y else "DIFFERENT"] += 1
print(len(fs), "documents")
for k, v in sorted(c.items(), key=str): print(*k, v)
