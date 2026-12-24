"""Plant one fault at a time in a copy of the playground and see which test notices. usage: plant.py REPOSITORY EVALUATOR KEPT_STARTS BROWSER.cjs"""
import concurrent.futures as cf, os, re, shutil, subprocess, sys, tempfile
R, E, K, B = map(os.path.abspath, sys.argv[1:]); A = "playground/alive.js"; P = "playground/app.js"
FAULTS = [("none", A, "", ""),
 ("a pair doesn't hold its fields", A, "for (const part of parts(value)) this.hold(part);", ""),
 ("finished parts of a waiting call don't count", A, "frame.names.length + frame.waits - operands.length : 0", "frame.names.length : 0"),
 ("a refused step counts", A, 'const covered = status === "paid" || status === "interrupted hold" || status === "interrupted commit";', "const covered = event.price[1] !== null;"),
 ("the last of equal peaks is named", A, "sum > this.peak)", "sum >= this.peak)"),
 ("the switch shows the wrong way", P, '$("goes").checked ? count.goes : count.stays', '$("goes").checked ? count.stays : count.goes'),
 ("To the end doesn't count", P, "performance.now() < until && advance()", "performance.now() < until && run.next()"),
 ("a call of itself keeps its caller", A, "(site.target === site.definition || this.goes)", "this.goes")]
def one(f):
    name, file, old, new = f; t = tempfile.mkdtemp(); shutil.copytree(R, t + "/r", ignore=shutil.ignore_patterns(".git", "lean", "compiler")); q = f"{t}/r/{file}"; s = open(q, encoding="utf-8").read()
    assert not old or s.count(old) == 1, name
    if old: open(q, "w", encoding="utf-8").write(s.replace(old, new))
    def run(*c): p = subprocess.run(c, capture_output=True, text=True, cwd=t + "/r"); return p.returncode, p.stdout + p.stderr
    out = [run("node", "playground/test/alive.mjs"), run("node", "playground/test/alive.mjs", "--reference", E, "--only", "drawn", "--draw", "30"), run("node", B, "playground/index.html", K)]
    shutil.rmtree(t); return name, ["-" if c == 0 else f"seen ({len(re.findall('^(?:WRONG|DIFFERS)', o, re.M)) or 'error'})" for c, o in out]
with cf.ThreadPoolExecutor(3) as x: got = list(x.map(one, FAULTS))
print(f"{'planted':<46}{'by hand':<14}{'30 drawn':<14}in the browser")
for n, r in got: print(f"{n:<46}{r[0]:<14}{r[1]:<14}{r[2]}")
ok = all(x == "-" for x in got[0][1]) and all(any(x != "-" for x in r) for _, r in got[1:]); print("each one is seen" if ok else "NOT as it should be"); sys.exit(not ok)
