"""The 843 documents of edition 4's set as compiled programs on Linux, also with faults planted in the C text, and starts beside them.
python3 -B set_compiled.py TREE EVALUATOR NEW_FOLDER [--fault A,B,...] [START.json...]     A START is held against the evaluator's record.
Like compiler/m2/development/a4_set.py, but with gcc and the stand-ins of editions/E3/tests/linux, in one build mode (production). Without a fault the outcome must be that of a4_set.json."""
import collections, hashlib, json, lzma, os, pathlib, re, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import again
args = sys.argv[1:]; faults = args.pop(args.index("--fault") + 1).split(",") if "--fault" in args else []
if faults: args.remove("--fault")
tree, evaluator, out, *starts = args; out = pathlib.Path(out); out.mkdir(); m2 = again.emitter(tree)
import a1_bundle, a1_emit
from c_forms import FLAGS
FAULTS = dict(
    wide=("m1_admission.c", "high+=low<v;", "high=(high+(low<v))&15;"),                                  # the carries of a column are counted in four bits
    sites=("m1_runtime.c", "r->called=e->i;", "r->called=(uint8_t)e->i;"),                               # the site of a call is kept in one byte
    parameters=("m1_runtime.c", "bool a1_receive(run *r,activation *f,size_t j,const cell *pass) {\n    cell *dest=f->cells+j;", "bool a1_receive(run *r,activation *f,size_t j,const cell *pass) {\n    cell *dest=f->cells+(j&7);"),    # and a parameter's number in three bits
    activations=("m1_runtime.c", "++r->activation;", "r->activation=(uint8_t)(r->activation+1);"))        # activations are counted in one byte
FAULTS.update(json.loads(os.environ.get("FAULTS", "{}")))
lock, objects, tests = threading.Lock(), {}, m2 / "editions/E4/tests"
def obj(units, name):
    key = hashlib.sha256(units[name] + b"".join(units[h] for h in sorted(units) if h.endswith(".h"))).hexdigest()[:20]
    with lock: mine = key not in objects; event = objects.setdefault(key, threading.Event())
    folder = out / "o" / key
    if mine:
        folder.mkdir(parents=True)
        for n, b in units.items():
            if n == name or n.endswith(".h"): (folder / n).write_bytes(b)
        event.why = subprocess.run(["gcc", *(f for f in FLAGS if not faults or f != "-Werror"), "-isystem", str(m2 / "editions/E3/tests/linux"), "-c", name, "-o", "u.o"], cwd=folder, capture_output=True, text=True).stderr
        event.set()
    event.wait(); assert (folder / "u.o").exists(), event.why
    return str(folder / "u.o")
def build(raw, name):
    units, _ = a1_bundle.bundle(raw, "production", None, 0)
    for f in faults:
        unit, old, new = FAULTS[f]; text = units[unit].decode(); n = text.count(old)
        if n == 0: raise SystemExit("fault %s: its text isn't there" % f)
        units[unit] = text.replace(old, new).encode()
    program = out / name; subprocess.run(["gcc", *(obj(units, n) for n in sorted(units) if n.endswith(".c")), "-o", str(program)], check=True); return program
def run(kind, program, raw, observer):
    path = out / ("%s.%s.json" % (hashlib.sha256(raw).hexdigest()[:16], threading.get_ident())); path.write_bytes(raw)
    c = again.Child(kind, program, tree, path, observer); text = c.p.stdout.read(); row = c.end(); path.unlink(); return row, text
def one(job):
    raw, name, due, refused = job; seen = []
    try: program = build(raw, name)
    except ValueError as why: return name, ["refused" if o in refused else "no image" for o in again_observers]
    for o in again_observers:
        try: row, text = run("compiled", program, raw, o)
        except (ValueError, AssertionError) as why: seen.append("refused" if o in refused else "no image"); continue
        want = due(o)
        if o in refused: seen.append("refused" if row["exit"] == 2 and not text and re.match("refused: ", row["stderr"]) else "DIFFERENT")
        elif row["exit"] == 0 and text == want and row["closed"] and not row["stderr"]: seen.append("match")
        elif row["exit"] == 3 and want.startswith(text): seen.append("incomplete")
        else: seen.append("DIFFERENT")
    program.unlink(); return name, seen
again_observers = ("ordinary", "linked-exact"); jobs = []
if __name__ == "__main__":
    records = {}
    for x in lzma.open(tests / "records.jsonl.xz", "rb").read().split(b"\n"):
        if x.strip(): n, o, t = json.loads(x); records[n, o] = t.encode()
    refused = {tuple(l.split("\t")[:2]) for l in (tests / "expected.tsv").read_text(encoding="utf-8").split("\n")[1:] if l and l.split("\t")[2] == "2"}
    for line in [] if "ONLY_STARTS" in os.environ else (tests / "starts.jsonl").read_bytes().split(b"\n")[:-1]:
        n = json.loads(line)["start"]; jobs.append((line + b"\n", "s-" + hashlib.sha256(n.encode()).hexdigest()[:12] + "-" + n[:40].replace("/", "_"), (lambda o, n=n: records.get((n, o), b"")), {o for o in again_observers if (n, o) in refused}))
    for s in starts:
        raw = pathlib.Path(s).read_bytes(); jobs.append((raw, "START-" + pathlib.Path(s).stem, (lambda o, raw=raw: run("evaluator", evaluator, raw, o)[1]), ()))
    with ThreadPoolExecutor(4) as pool: rows = list(pool.map(one, jobs))
    count = collections.Counter(x.split(":")[0] for n, s in rows if n[:2] == "s-" for x in s); print("faults", faults, "| the set:", dict(count))
    print("  documents that differ:", [n[15:] for n, s in rows if n[:2] == "s-" and "DIFFERENT" in s][:12]); print("  starts:", {n[6:]: s for n, s in rows if n[:2] == "ST"})
