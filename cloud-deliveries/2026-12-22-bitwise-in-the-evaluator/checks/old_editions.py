"""The evaluator before and after the patch on every start document of an older profile: exit, records and messages, byte for byte.
Usage: old_editions.py REPO BEFORE AFTER [FILE.jsonl ...]   Extra files: one start in a line; a4-pair in them is read as a3b-pair.
Documents: every JSON object with a context and a program in compiler/m2/editions and in the evaluator's own start files."""
import collections, glob, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
repo, before, after = sys.argv[1:4]
docs = {}
def take(d):
    if isinstance(d, dict) and "context" in d and "program" in d and isinstance(d["context"], dict) and "descriptors" in d["context"]:
        docs.setdefault(json.dumps(d, ensure_ascii=False, separators=(",", ":")), d)
    elif isinstance(d, (dict, list)):
        for x in d.values() if isinstance(d, dict) else d: take(x)
for f in sorted(glob.glob(repo + "/compiler/m2/editions/**/*.json", recursive=True) + glob.glob(repo + "/reference/ocaml/*starts.json")):
    take(json.load(open(f, encoding="utf-8")))
kept = len(docs)
for f in sys.argv[4:]:
    for l in open(f, encoding="utf-8"): take(json.loads(l.replace('"a4-pair"', '"a3b-pair"')))
def ask(exe, key, ob, b):
    p = subprocess.run([exe, key, ob, "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60); return p.returncode, p.stdout, p.stderr
def one(t):
    text, d, ob = t; key = d.get("fixture_key") or "%s/%s" % (d.get("batch"), d.get("start"))
    if "reading" in d: key += "/%s" % d["reading"]
    a, b = ask(before, key, ob, text.encode()), ask(after, key, ob, text.encode())
    last = b'"private-event"' in a[1]
    return a == b, d["context"]["descriptors"].get("profile"), "ran" if last else "report" if a[1] else "exit %d" % a[0], text
count, bad = collections.Counter(), []
with ThreadPoolExecutor(4) as pool:
    for same, profile, kind, text in pool.map(one, [(t, d, o) for t, d in docs.items() for o in ("ordinary", "linked-exact")]):
        count[profile, kind] += 1
        if not same: bad.append(text)
for k, n in sorted(count.items(), key=str): print("%6d %s %s" % (n, *k))
print("documents", len(docs), "of the repository", kept, "runs", sum(count.values()), "different", len(bad)); print(*bad[:3], sep="\n"); sys.exit(bool(bad))
