"""try_changed_page.py REPOSITORY PROGRAM: seal.py on a page with one sentence changed, in a clone that is thrown away. PROGRAM: the evaluator of main."""
import json, subprocess, sys, tempfile
from pathlib import Path
repo, program = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
OLD, NEW = "Exact arithmetic only.", "Exact arithmetic only, never rounded."
HERE = Path(__file__).resolve().parent.parent / "set"
bad = 0
def step(title, want, says, argv, cwd):
    global bad
    p = subprocess.run([sys.executable, "-I", "-B", *map(str, argv)], cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    said = p.stdout.decode(); ok = p.returncode == want and all(x in said for x in says); bad += not ok
    print("%s %s: exit %d" % ("ok   " if ok else "WRONG", title, p.returncode)); print("      " + "\n      ".join(x[:230] for x in said.strip().split("\n") if not x.startswith(("changed:", "OPEN"))))
with tempfile.TemporaryDirectory() as f:
    git = lambda *a: subprocess.run(["git", "-C", f + "/c", *a], check=True, capture_output=True).stdout.decode().strip()
    subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", str(repo), f + "/c"], check=True, capture_output=True)
    git("checkout", "-q", "--detach", subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, check=True).stdout.decode().strip())
    c = Path(f) / "c"; e3 = c / "compiler/m2/editions/E3"; tests = e3 / "tests"
    import shutil; shutil.copytree(HERE, tests, ignore=shutil.ignore_patterns("__pycache__"))
    page = (e3 / "EDITION.md").read_bytes(); assert page.count(OLD.encode()) == 1
    (e3 / "EDITION.md").write_bytes(page.replace(OLD.encode(), NEW.encode()))
    git("add", "-A"); git("-c", "user.name=trial", "-c", "user.email=trial@example.invalid", "commit", "-q", "-m", "one sentence changed"); commit = git("rev-parse", "HEAD")
    step("the set beside the changed page doesn't run", 2, ["EDITION.md isn't the one"], [tests / "run.py", "evaluator", program, "-"], f)
    step("sealing: the sentence has no row yet", 1, ["CHANGED  E3-b: " + NEW, "REFUSED"], [tests / "seal.py", "trial", commit, program, "one sentence changed"], f)
    step("sealing for the old commit beside the new page", 1, ["one folder up isn't the one of commit"], [tests / "seal.py", "trial", commit + "~1", program, "one sentence changed"], f)
    rows = [json.loads(x) for x in (tests / "sentences.jsonl").read_bytes().decode().split("\n") if x]
    hit = [r for r in rows if r["words"] == OLD]; assert len(hit) == 1; hit[0]["words"] = NEW
    (tests / "sentences.jsonl").write_bytes("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode())
    step("sealing as final, points are open", 1, ["open: "], [tests / "seal.py", "final", commit, program, "one sentence changed"], f)
    step("sealing as a trial, now with the row", 0, ["AS A TRIAL"], [tests / "seal.py", "trial", commit, program, "one sentence changed"], f)
    step("the set runs beside the changed page", 3, ["320 ran under both observers, 0 failed, 0 not run", "NOT BOUND: the seal is a trial"], [tests / "run.py", "evaluator", program, "-"], f)
    step("compare names what changed", 0, ["answers changed: 0", "- E3-b: " + OLD, "+ E3-b: " + NEW], [tests / "seal.py", "compare", HERE], f)
sys.exit(bad > 0)
