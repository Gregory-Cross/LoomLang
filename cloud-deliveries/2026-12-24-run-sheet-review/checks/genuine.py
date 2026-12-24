"""genuine.py TOOLDIR TREE EVALUATOR KIND... : every genuine start of the tree, both observers, through the run sheet.
The expected word is made from a run through a pipe and, where the repository keeps records, from those, never from the tool.
KIND: suites e3 mixed loose e4. Each run: make a sheet, compare the four files, check it, check it with a second run."""
import collections, contextlib, hashlib, io, json, lzma, pathlib, runpy, shutil, subprocess, sys, tempfile, concurrent.futures as cf
sys.dont_write_bytecode = True
P = pathlib.Path; tool, tree, ev, *kinds = sys.argv[1:]; tree = P(tree); sys.path.insert(0, tool); import run_sheet as r
BOTH = ("ordinary", "linked-exact"); jobs = []; skipped = collections.Counter()   # (group, name, key or None, observer, bytes, expected digest or None)
def sha(b): return hashlib.sha256(b).hexdigest()
def suites():
    m = runpy.run_path(str(tree/"reference/ocaml/run.py"))
    for suite, (gen, n) in m["SUITES"].items():
        c = 0
        for name, obs, *a in gen({}):
            for o in obs:
                c += 1
                if a[0] == "program": jobs.append((suite, name, name, o, bytes.fromhex(a[1]), None))
                else: skipped[suite + ", called with " + a[0]] += 1
        assert c == n, (suite, c, n)
def e3():
    d = tree/"compiler/m2/editions/E3/tests"
    for l in open(d/"expected.jsonl", encoding="utf-8"):
        e = json.loads(l); raw = (d/"documents"/(e["name"]+".json")).read_bytes()
        for o in e["answers"]:
            jobs.append(("E3 set, final LF taken off", e["name"], None, o, raw[:-1], None)); jobs.append(("E3 set, file as it is", e["name"], None, o, raw, None))
def e4():
    d = tree/"compiler/m2/editions/E4/tests"; want = {}
    for l in open(d/"expected.tsv", encoding="utf-8").read().splitlines()[1:]:
        n, o, x, b, h = l.split("\t"); want[n, o] = (int(x), int(b), h)
    names = [l.split("\t")[0] for l in open(d/"SET.tsv", encoding="utf-8").read().splitlines()[1:]]; docs = (d/"starts.jsonl").read_bytes().split(b"\n")[:-1]; assert len(names) == len(docs) == 565
    for n, raw in zip(names, docs):
        for o in BOTH: jobs.append(("E4 set", n, None, o, raw, want.pop((n, o))))
    assert not want
def looks(d): return isinstance(d, dict) and "batch" in d and "context" in d and "grant" in d
def mixed():
    for f in sorted(tree.glob("compiler/m2/editions/*/mixed/*")):
        if f.suffix in (".json", ".jsonl"):
            for i, raw in enumerate(f.read_bytes().splitlines(True) if f.suffix == ".jsonl" else [f.read_bytes()]):
                try: ok = looks(json.loads(raw))
                except ValueError: ok = False
                if ok: [jobs.append(("mixed " + f.parts[-3], f"{f.name}:{i}", None, o, raw, None)) for o in BOTH]
def loose():
    seen = set()
    for f in sorted([*tree.glob("examples/**/*.json"), *tree.glob("docs/**/*.json"), *tree.glob("playground/**/*.json"), *tree.glob("tests/**/*.json"), *tree.glob("contrib/**/*.json"), *tree.glob("compiler/m2/**/*.json"), *tree.glob("contrib/**/*.jsonl")]):
        if "editions/E3/tests" in str(f) or "/mixed/" in str(f) or "editions/E4/tests" in str(f): continue
        for i, raw in enumerate(f.read_bytes().splitlines(True) if f.suffix == ".jsonl" else [f.read_bytes()]):
            try: ok = looks(json.loads(raw))
            except (ValueError, RecursionError): ok = False
            if ok and raw not in seen: seen.add(raw); [jobs.append(("loose " + f.relative_to(tree).parts[0], str(f.relative_to(tree)), None, o, raw, None)) for o in BOTH]
def go(j):
    group, name, key, o, raw, want = j; bad = []
    k = key or r.key(raw)
    if key and r.key(raw) != key: bad.append(f"key {r.key(raw)!r}, the suite says {key!r}")
    p = subprocess.run([ev, k, o, "program-stdin", str(len(raw))], input=raw, capture_output=True)
    last = json.loads(p.stdout.splitlines()[-1])["kind"] if p.stdout else ""
    word = "refused" if p.returncode == 2 and not p.stdout or p.returncode == 0 and last == "pre-entry" else "finished" if p.returncode == 0 and last in ("public-projection", "check-reader") else f"?? {p.returncode} {last}"
    if want and (p.returncode, len(p.stdout), sha(p.stdout)) != want: bad.append("the evaluator's record isn't the one that the set keeps")
    t = P(tempfile.mkdtemp(dir=SC)); (t/"s.json").write_bytes(raw)
    try:
        s, why, h = r.run(t/"s.json", t/"f", ev, o)
        got = {x.name: x.read_bytes() for x in (t/"f").iterdir()}
        if (got["start.json"], got["record.jsonl"], got["stderr.txt"], s["exit"]) != (raw, p.stdout, p.stderr, p.returncode): bad.append("other bytes than through a pipe")
        if sha(got["run.json"]) != h or s["program"]["sha256"] != EV: bad.append("a fingerprint")
        if s["ended"] != word: bad.append(f"says {s['ended']} ({why[:150]}), expected {word}")
        with contextlib.redirect_stdout(io.StringIO()):
            for a in ((), (ev,)):
                if r.check(t/"f", *a)[0]["ended"] != word: bad.append("check")
    except Exception as e: bad.append(f"{type(e).__name__}: {e}")
    shutil.rmtree(t); return group, word, last, [f"{group} | {name} | {o} | {b}" for b in bad]
EV = sha(P(ev).read_bytes()); SC = tempfile.mkdtemp()
for k in kinds: globals()[k]()
if __name__ == "__main__":
    c = collections.Counter(); bad = []
    with cf.ProcessPoolExecutor(4) as e:
        for g, w, l, b in e.map(go, jobs, chunksize=8): c[g, w, l] += 1; bad += b
    print("tool", sha((P(tool)/"run_sheet.py").read_bytes())[:16], "evaluator", EV[:16])
    for k, v in sorted(c.items()): print(f"{v:6} {' | '.join(k)}")
    for k, v in skipped.items(): print(f"{v:6} no sheet possible: {k}")
    print("\n".join(bad[:40])); print(f"{sum(c.values())} runs, {len(bad)} complaints"); shutil.rmtree(SC); sys.exit(bool(bad))
