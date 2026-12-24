"""Build every start of a folder with again.py and compare both sides, both observers, as they run.
python3 -B panel.py STARTS_FOLDER BUILDS_FOLDER EVALUATOR RESULT.jsonl JOBS [--logs FILES_OF_0606...] [--only ID,ID] [--skip ID,ID] [--observers ordinary]
LOOM_TREE is the tree. With --logs, each unit of the C text is held against the digest that 0606 logged for the same start."""
import json, os, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import again
args = sys.argv[1:]
def option(name, many=False):
    if name not in args: return []
    at = args.index(name); end = next((i for i in range(at + 1, len(args)) if args[i].startswith("--")), len(args))
    got = args[at + 1:end]; del args[at:end]; return got
logs, only, skip = option("--logs"), option("--only"), option("--skip"); observers = option("--observers") or ["ordinary", "linked-exact"]
starts, builds, evaluator, result, jobs = args; tree = os.environ["LOOM_TREE"]
logged = {}
for f in logs:
    for line in open(f):
        r = json.loads(line)
        if "unit_sha" in (r.get("build") if type(r.get("build")) is dict else {}): logged[r["id"]] = r["build"]
ids = [p.stem for p in sorted(pathlib.Path(starts).glob("*.json"), key=lambda p: p.stem) if p.stem != "PLAN"]
if only: ids = [i for i in only[0].split(",") if i in ids]
if skip: ids = [i for i in ids if i not in skip[0].split(",")]
pathlib.Path(builds).mkdir(exist_ok=True)
def one(job):
    i, o = job
    row = again.compare(pathlib.Path(builds) / i / "program", tree, evaluator, pathlib.Path(starts) / (i + ".json"), o)
    return dict(id=i, observer=o, **row)
units = {}
for i in ids:
    row = again.build(tree, pathlib.Path(starts) / (i + ".json"), pathlib.Path(builds) / i)
    if i in logged: units[i] = row["sources"] == logged[i]["unit_sha"]
print("built", len(ids), "| C text equal to 0606's in every unit:", sum(units.values()), "of", len(units), [i for i in units if not units[i]])
with open(result, "a") as f, ThreadPoolExecutor(int(jobs)) as pool:
    n = dict(SAME=0, DIFFERENT=0)
    for r in pool.map(one, [(i, o) for i in ids for o in observers]):
        n[r["verdict"]] += 1; f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
        if r["verdict"] != "SAME": print("NOT THE SAME", json.dumps(r)[:900])
print(n)
