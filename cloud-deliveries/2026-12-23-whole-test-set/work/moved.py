"""moved.py REPOSITORY: what of the set is only moved from the reviewed parts, and what is new. Reads commits, trusts no text of this delivery.

It puts the set together again from the three public commits (the folder, set.patch, second.patch), checks the seal of the second review, and compares."""
import gzip, hashlib, json, subprocess, sys, tempfile
from pathlib import Path
SET = Path(__file__).resolve().parent.parent / "set"; repo = Path(sys.argv[1]).resolve()
PARTS = ("6f4992a", "cloud-deliveries/2026-12-23-one-test-set/set"), ("2d6d4a9", "cloud-deliveries/2026-12-23-review-of-the-test-set/patch/set.patch"), ("afacb14", "cloud-deliveries/2026-12-23-repaired-set-review/patch/second.patch")
git = lambda *a: subprocess.run(["git", "-C", str(repo), *a], capture_output=True, check=True).stdout
sha = lambda b: hashlib.sha256(b).hexdigest()
lines = lambda raw: [json.loads(x) for x in raw.decode().split("\n") if x]
bad = 0
def say(ok, *what):
    global bad
    bad += not ok; print("ok   " if ok else "WRONG", *what)
with tempfile.TemporaryDirectory() as f:
    f = Path(f); subprocess.run(["git", "init", "-q", str(f)], check=True)
    for name in git("ls-tree", "-r", "--name-only", *PARTS[0]).decode().split("\n")[:-1]:
        (f / name).parent.mkdir(parents=True, exist_ok=True); (f / name).write_bytes(git("cat-file", "blob", PARTS[0][0] + ":" + name))
    for commit, name in PARTS[1:]:
        (f / "p").write_bytes(git("cat-file", "blob", commit + ":" + name)); subprocess.run(["git", "-c", "core.autocrlf=false", "-c", "core.whitespace=cr-at-eol", "apply", "--whitespace=nowarn", "p"], cwd=f, check=True)
    old = f / PARTS[0][1]; seal = sha((old / "set.json").read_bytes())
    say(seal == "00a005aed1074574402c33cea5d996b0924fb840af548905d5748731014018bc", "seal of the folder and the two patches:", seal)
    top = json.loads((old / "set.json").read_bytes())
    say(all(sha((old / n).read_bytes()) == d for n, d in top["files"].items()), "its files are those that this seal names")
    was, now = ({r["name"]: r for r in lines((x / "expected.jsonl").read_bytes())} for x in (old, SET))
    same = [n for n in was if n in now and (old / "documents" / (n + ".json")).read_bytes() == (SET / "documents" / (n + ".json")).read_bytes()]
    say(len(same) == len(was) == 310, "documents moved unchanged:", len(same), "of", len(was))
    print("      new documents:", *sorted(now.keys() - was.keys()))
    a = {(n, o): t for n, o, t in lines(gzip.decompress((old / "records-decided.jsonl.gz").read_bytes()))}
    b = {(n, o): t for n, o, t in lines(gzip.decompress((SET / "records.jsonl.gz").read_bytes()))}
    say(all(b.get(k) == t for k, t in a.items()), "records moved unchanged:", sum(b.get(k) == t for k, t in a.items()), "of", len(a), "; new records:", len(b) - len(a))
    differ = [(n, o) for n in was for o, e in was[n]["decided"].items() if {k: v for k, v in now[n]["answers"][o].items() if k != "words_on_main"} != e]
    say(not differ, "endings, digests and words of the 310 documents moved unchanged; differ:", *differ)
    more = sorted({n for n in now for e in now[n]["answers"].values() if "words_on_main" in e}); print("      beside the old words stand those of main in:", *more)
    say(all(now[n]["source"] == was[n]["source"] for n in was), "the word on who made each of the 310 is unchanged")
    p, q = ({(r["section"], r["words"]): r for r in lines((x / "sentences.jsonl").read_bytes())} for x in (old, SET))
    print("      sentences: %d rows moved unchanged, %d re-pointed, %d new, %d gone" % (sum(q.get(k) == r for k, r in p.items()), sum(k in q and q[k] != r for k, r in p.items()), len(q.keys() - p.keys()), len(p.keys() - q.keys())))
    c, d = (json.loads((x / "compiled.json").read_bytes()) for x in (old, SET))
    print("      compiled.json: not run %d -> %d; words moved unchanged %d of %d, new %s, gone or changed %s" % (len(c["not_run"]), len(d["not_run"]), sum(d["words"].get(k) == v for k, v in c["words"].items()), len(c["words"]), sorted(d["words"].keys() - c["words"].keys()), sorted(k for k, v in c["words"].items() if d["words"].get(k) != v)))
    say(all((old / "linux" / n).read_bytes() == (SET / "linux" / n).read_bytes() for n in ("io.h", "windows.h")), "linux/ moved unchanged")
sys.exit(bad > 0)
