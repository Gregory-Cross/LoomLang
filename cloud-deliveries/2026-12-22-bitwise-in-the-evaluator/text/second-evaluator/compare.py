"""Runs the author's program on the starts of starts.mjs and compares the digest of the whole record with my prediction.
Usage: compare.py AUTHOR_CASES_FOLDER PREDICTIONS...   (opened only after the predictions were written)"""
import collections, hashlib, json, sys
sys.path.insert(0, sys.argv[1])
import evaluate
kinds, bad, seen = collections.Counter(), [], 0
for name in sys.argv[2:]:
    for line in open(name, encoding="utf-8", newline="\n"):
        ob, code, dig, why, text = line.rstrip("\n").split("\t"); seen += 1
        try:
            c, out = evaluate.run(json.loads(text), ob)
        except Exception as e:
            c, out = 99, [type(e).__name__ + str(e)[:80]]
        rec = "" if c else "".join(x + "\n" for x in out)
        same = c == int(code) and hashlib.sha256(rec.encode()).hexdigest() == dig
        k = why if code == "0" else "exit 2"
        kinds[("same" if same else "DIFFERENT"), k] += 1
        if not same: bad.append((c, out[0][:90] if c else "", code, why, text, ob))
for k, n in sorted(kinds.items(), key=lambda t: -t[1]): print("%7d %-9s %s" % (n, *k))
print("compared", seen, "different", len(bad))
with open("/dev/stderr", "w") as f:
    for b in bad[:int(400)]: f.write("\t".join(map(str, b)) + "\n")
sys.exit(bool(bad))
