"""Run the evaluator on every E3 start of the repository (both observers) and on the 13 bound suites (904 runs),
and on starts with a scheduled stop derived from the E3 starts;
store the raw streams for the other scripts. The records are not kept in the repository (27 MB).

usage: python3 -B corpus.py REPOSITORY EVALUATOR OUT.pickle
One entry: (group, name, observer, document bytes or None, exit code, standard output, standard error)."""
import hashlib, importlib.util, json, pathlib, pickle, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
repo, exe, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(), sys.argv[3]
jobs = []
for folder in ("mixed", "derived", "gaps", "prices"):
    for f in sorted((repo / "compiler/m2/editions/E3" / folder).glob("*.json")):
        raw = f.read_bytes(); x = json.loads(raw)
        if not (isinstance(x, dict) and "batch" in x and "start" in x): print("not a start:", f.name); continue
        body = raw.rstrip(b"\n")
        for o in ("ordinary", "linked-exact"):
            jobs.append(("E3-" + folder, f.stem, o, body, [str(exe), x["batch"] + "/" + x["start"], o, "program-stdin", str(len(body))]))
spec = importlib.util.spec_from_file_location("ref_run", repo / "reference/ocaml/run.py")
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
want = {}
for suite, (starts, runs) in sorted(R.SUITES.items()):
    want[suite] = (runs, R.REFERENCE_RECORDS[suite][None])
    for n, allowed, *a in starts({}):
        for o in allowed: jobs.append(("suite-" + suite, n, o, None, [str(exe), n, o, *a]))
def one(j):
    r = subprocess.run(j[4], input=j[3], capture_output=True, timeout=60)
    return (*j[:4], r.returncode, r.stdout, r.stderr)
with ThreadPoolExecutor(2) as pool: res = list(pool.map(one, jobs))
# The repository's E3 starts hold no scheduled stop. Derive some: the middle and the last committed event, three phases.
more = []
for g, n, o, body, code, text, err in res:
    if g not in ("E3-mixed", "E3-gaps") or o != "linked-exact" or code: continue
    paid = [r for r in map(json.loads, text.splitlines()) if r["kind"] == "private-event" and r["phase"] == "Commit"]
    for e in ({len(paid) // 2, len(paid) - 1} if paid else ()):
        for after in ("before-quote", "hold", "commit"):
            d = json.loads(body); d["context"]["schedule"] = {"selection": [paid[e][k] for k in ("definition", "occurrence", "visit")], "after": after, "cause": "stop at " + after}
            b = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
            more += [("E3-stops", f"{n}-{e}-{after}", q, b, [str(exe), d["batch"] + "/" + d["start"], q, "program-stdin", str(len(b))]) for q in ("ordinary", "linked-exact")]
with ThreadPoolExecutor(2) as pool: res += list(pool.map(one, more))
for s, (runs, (size, sha)) in want.items():
    b = [r[5] for r in res if r[0] == "suite-" + s]
    assert len(b) == runs and len(b"".join(b)) == size and hashlib.sha256(b"".join(b)).hexdigest() == sha, s
pickle.dump(res, open(out, "wb"))
for g, n in sorted(Counter(r[0] for r in res).items()):
    q = [r for r in res if r[0] == g]
    print(f"{g:14} runs {n:4} bytes {sum(len(r[5]) for r in q):9} lines {sum(r[5].count(b'\n') for r in q):6} exits {dict(Counter(r[4] for r in q))}")
print("all", len(res), sum(len(r[5]) for r in res))
