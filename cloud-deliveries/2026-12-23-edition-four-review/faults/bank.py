#!/usr/bin/env python3
"""The earlier banks of changed evaluators against the set of the final tree.
    python3 bank.py TREE BUILD_FOLDER MUTANTS.json OUT.tsv PART PARTS
Each mutant is a list of exact replacements in reference/ocaml/src/program.ml, staged by the project's own functions, linked with
the objects of BUILD_FOLDER (from linux-quickstart.py). Every document of the large set is run for both observers; a kill is a run
whose exit or bytes aren't those of expected.tsv. OUT has: id, state, documents of the small set that notice it, of the full set, first one."""
import hashlib, importlib.util, json, os, shutil, subprocess, sys, tempfile
sys.dont_write_bytecode = True
tree, ref, bank, out, part, parts = *sys.argv[1:5], int(sys.argv[5]), int(sys.argv[6])
O = os.path.join(tree, "reference/ocaml"); sys.path.insert(0, O)
sp = importlib.util.spec_from_file_location("ocaml_run", O + "/run.py"); R = importlib.util.module_from_spec(sp); sp.loader.exec_module(R)
src = open(O + "/src/program.ml", "rb").read(); T = os.path.join(tree, "compiler/m2/editions/E4/tests/")
small = {l.split("\t")[0] for l in open(T + "SET.tsv", encoding="utf-8").read().splitlines()[1:] if l.split("\t")[1] == "small"}
want = {}
for l in open(T + "expected.tsv", encoding="utf-8").read().splitlines()[1:]: n, o, x, b, h = l.split("\t"); want[n, o] = (int(x), int(b), h)
docs = [(json.loads(l), l + b"\n") for l in open(T + "starts.jsonl", "rb").read().split(b"\n")[:-1]]
assert len(small) == 176 and len(docs) == 552
def staged(d): return R.guard_profile(R.program_profile(d, False, dict(path="program.ml", bytes=len(d), sha256=hashlib.sha256(d).hexdigest()), "program.ml"), False)
def build(m, d):
    data = src
    for e in m["edits"]:
        if data.count(e["old"].encode()) != 1: return "TEXT GONE (found %d times)" % data.count(e["old"].encode())
        data = data.replace(e["old"].encode(), e["new"].encode())
    for f in os.listdir(ref):
        if f.endswith((".cmi", ".cmx", ".o", ".ml", ".mli")): shutil.copy(os.path.join(ref, f), d)
    try: open(d + "/program.ml", "wb").write(staged(data))
    except ValueError as x: return "STAGING " + str(x)[:80]
    q = subprocess.run(["bash", os.path.join(os.path.dirname(os.path.abspath(__file__)), "relink.sh")], cwd=d, capture_output=True, text=True)
    return "NO BUILD " + q.stderr[-150:].replace("\n", " ") if q.returncode else ""
def kills(d):
    k = {}
    late = 0
    for j, raw in docs:
        for o in ("ordinary", "linked-exact"):
            try: q = subprocess.run([d + "/evaluator", j["batch"] + "/" + j["start"], o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=5); got = (q.returncode, len(q.stdout), hashlib.sha256(q.stdout).hexdigest())
            except subprocess.TimeoutExpired: got = None; late += 1
            w = want[j["start"], o]
            if got is None or got[0] != w[0] or got[1:] != w[1:]: k.setdefault(j["start"], got and got[0])
            if late > 6: return k
    return k
with open(out + ".%d" % part, "w") as f:
    for m in json.load(open(bank))[part::parts]:
        d = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
        bad = build(m, d)
        if bad: row = (m["id"], bad, "", "", "")
        else: k = kills(d); row = (m["id"], "ran", str(len(set(k) & small)), str(len(k)), next(iter(k), ""))
        f.write("\t".join(row) + "\n"); f.flush(); shutil.rmtree(d)
