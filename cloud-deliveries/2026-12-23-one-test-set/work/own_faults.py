"""Faults of this delivery's own in the runner and in the expected records. Each is planted in a copy of set/, and everything is sealed again, as by someone
who believes in it. A fault in the runner must be noticed by cases.py, one in the expected answers by a run against a sound program.
python3 -B own_faults.py DECIDED_EVALUATOR REPOSITORY [DECIDED_TREE]   exit 0: all noticed"""
import concurrent.futures as cf, gzip, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
SET = Path(__file__).resolve().parents[1] / "set"
RUNNER = {
 "R1 a refusal may come with records": ("    if out:\n        return \"refused, but", "    if False:\n        return \"refused, but"),
 "R2 the words of a refusal are not compared": ("    if message != words:\n", "    if False:\n"),
 "R3 not run counts as a pass": ("    if idle or unasked or bound == \"-\" or ran != len(suite[\"expected\"]):", "    if unasked or bound == \"-\":"),
 "R4 only the ordinary observer is judged": ("        for o in OBSERVERS:\n            want, words", "        for o in OBSERVERS[:1]:\n            want, words"),
 "R5 a file too many is not noticed": ("    need(not there - listed,", "    need(True,"),
 "R6 the lengths of two records are not compared": ("        return None if out == stored else place(stored, out)", "        return None if all(a == b for a, b in zip(out.split(b\"\\n\"), stored.split(b\"\\n\"))) else place(stored, out)"),
 "R7 a document that isn't run needs no listing": ("            wrong = [] if why and why[\"kind\"] == reason else [", "            wrong = [] if True else ["),
 "R9 what a program wrote before its stack ended is not compared": ("                if said:\n", "                if False:\n"),
 "R8 the digest of the program is not compared": ("    if bound != \"-\" and bound != actual:", "    if False:"),
}
def rows(p): return [json.loads(x) for x in p.read_text(encoding="utf-8").split("\n") if x]
def write(p, r): p.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in r), encoding="utf-8")
def records(s, change):
    p = s / "records-decided.jsonl.gz"; r = [json.loads(x) for x in gzip.decompress(p.read_bytes()).decode().split("\n") if x]
    change(r); p.write_bytes(gzip.compress("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in r).encode()))
    import hashlib; have = {(n, o): hashlib.sha256(t.encode()).hexdigest() for n, o, t in r}; e = rows(s / "expected.jsonl")
    for x in e:
        for o, a in x["decided"].items():
            if a["exit"] == 0: a["sha256"] = have[x["name"], o]
    write(s / "expected.jsonl", e)
def x1(s):
    def f(r): r[0][2] = r[0][2].replace('"requested":[1,0]', '"requested":[1,1]', 1)
    records(s, f)
def x2(s):
    def f(r):
        for x in r:
            if x[2].count('["formed",2]') and x[1] == "ordinary": x[2] = x[2].replace('["formed",2]', '["formed",1]'); return
        raise AssertionError
    records(s, f)
def x3(s):
    e = rows(s / "expected.jsonl"); x = next(x for x in e if x["decided"]["ordinary"]["ending"] == "2 grounds")
    for rule in ("decided", "today"):
        for a in x[rule].values(): a["ending"] = "3 grounds"; a["words"] = a["words"].replace("has 2", "has 3")
    write(s / "expected.jsonl", e); c = json.loads((s / "compiled.json").read_text())
    if x["name"] in c["words"]: c["words"][x["name"]] = {o: w and w.replace("has 2", "has 3") for o, w in c["words"][x["name"]].items()}
    (s / "compiled.json").write_text(json.dumps(c, ensure_ascii=False))
def x4(s):
    def f(r):
        a, b = [x for x in r if x[1] == "ordinary" and '"result":' in x[2]][:2]; a[2], b[2] = b[2], a[2]
    records(s, f)
def x5(s):
    def f(r):
        a = next(x for x in r if x[1] == "linked-exact" and '"available"' in x[2].split("\n")[-2]); a[2] = a[2].replace('"selected_debit":[1,0]', '"selected_debit":[0,0]', 1)
    records(s, f)
def x6(s):
    e = rows(s / "expected.jsonl"); x = next(x for x in e if x["decided"]["ordinary"]["ending"] == "document error" and "/program" in x["decided"]["ordinary"]["words"])
    for a in x["decided"].values(): a["words"] = "program: unknown member extra at /extra"
    write(s / "expected.jsonl", e)
def x7(s):
    c = json.loads((s / "compiled.json").read_text()); x = next(x for x in rows(s / "expected.jsonl") if x["name"] not in c["not_run"]); c["not_run"][x["name"]] = dict(kind="rules", reason="not true")
    (s / "compiled.json").write_text(json.dumps(c, ensure_ascii=False))
EXPECTED = {"X1 one stored demand is 1 too high in construction": x1, "X2 a formed value has the name of the one before": x2, "X3 a ground too many is expected": x3, "X4 the records of two documents are exchanged": x4,
            "X5 a stored sample is lost": x5, "X6 another cause of a refusal is expected": x6, "X7 a document that runs is listed as not run": x7}
def go(item):
    title, what = item
    with tempfile.TemporaryDirectory() as t:
        s = Path(t) / "set"; shutil.copytree(SET, s, ignore=shutil.ignore_patterns("__pycache__"))
        if title[0] == "R":
            p = s / "run.py"; text = p.read_text(encoding="utf-8"); assert text.count(what[0]) == 1, title; p.write_text(text.replace(*what), encoding="utf-8")
            r = subprocess.run([sys.executable, "-B", str(s / "cases.py")], capture_output=True, text=True); lines = [l for l in r.stdout.split("\n") if l.startswith("WRONG")]
            return title, r.returncode == 1 and bool(lines), "%d cases: %s" % (len(lines), lines[0][15:] if lines else "-")
        what(s); q = subprocess.run([sys.executable, "-B", str(s / "seal.py"), "a planted fault"], capture_output=True, text=True)
        if q.returncode: return title, "Damaged" in q.stderr, "not even sealed: " + q.stderr.strip().split("\n")[-1][:120]
        side = ["compiled", sys.argv[3] if len(sys.argv) > 3 else sys.argv[2]] if title.startswith("X7") else ["evaluator", sys.argv[1]]
        d = subprocess.run([sys.executable, "-B", str(s / "run.py"), "digest", side[1]], capture_output=True, text=True).stdout.strip()
        r = subprocess.run([sys.executable, "-B", str(s / "run.py"), *side, d, "decided"], capture_output=True, text=True); lines = [l for l in r.stdout.split("\n") if l.startswith("FAILED ")]
        return title, r.returncode == 1 and bool(lines), "exit %d, %s" % (r.returncode, lines[0] if lines else r.stdout[-200:] + r.stderr[-200:])
if __name__ == "__main__":
    with cf.ThreadPoolExecutor(3) as pool: got = list(pool.map(go, [*RUNNER.items(), *EXPECTED.items()]))
    for title, ok, how in got: print("%-8s %s\n         %s" % ("noticed" if ok else "MISSED", title, how))
    print(sum(ok for _, ok, _ in got), "of", len(got), "noticed"); sys.exit(any(not ok for _, ok, _ in got))
