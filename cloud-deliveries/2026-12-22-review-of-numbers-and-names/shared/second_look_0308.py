"""Second look at 0308 by the coordinator: another 200 of the 2,630 ledger rows, documents taken straight from Git, bytes of the record hashed.
python3 -B second_look_0308.py REF REPO AUTHOR_FOLDER"""
import glob, hashlib, json, random, subprocess, sys
import ref
R, G, F = sys.argv[1:4]
git = lambda *a: subprocess.run(["git", "-C", G, *a], capture_output=True, check=True).stdout
docs = {}
for bank, b in (("0281", "origin/dot/0281-every-pair-of-forms"), ("0282", "origin/dot/0282-starts-for-rules")):
    for f in git("ls-tree", "-r", "--name-only", b, "dot-deliveries").decode().split("\n"):
        n = f.rsplit("/", 1)[-1]
        if "DOT-" + bank in f and n.endswith(".jsonl") and n.startswith(("DOCUMENTS", "STARTS")): docs[bank, n] = git("show", b + ":" + f).split(b"\n")
rows = [json.loads(l) for f in sorted(glob.glob(F + "/RUNS-*.jsonl")) for l in open(f, encoding="utf-8")]
sha = lambda b: hashlib.sha256(b).hexdigest(); bad = seen = 0
pick = random.Random("second look").sample(rows, 200)
for r in pick:
    d = docs[r["bank"], r["doc_file"]][r["doc_line"] - 1] + b"\n"; a = r["actual"]
    if sha(d) != r["doc_sha256"]: print("document", r["id"]); bad += 1; continue
    x, out, err = ref.run(R, d, r["observer"]); bad += (x, len(out), sha(out)) != (a["exit"], a["record_bytes"], a["record_sha256"])
    j = json.loads(d); j["grant"]["W"] += 1; seen += sha(ref.run(R, j, r["observer"])[1]) != a["record_sha256"]
print("ledger rows", len(rows), "drawn", len(pick), {o: sum(p["observer"] == o for p in pick) for o in ("ordinary", "linked-exact")}, "different", bad, "| planted (grant one higher) seen in", seen)
