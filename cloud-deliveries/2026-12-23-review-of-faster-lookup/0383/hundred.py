"""The author's 100 proposed test documents (HUNDRED.jsonl) under own.py and the reference. usage: hundred.py REF SHARED_DIR DELIVERY_DIR"""
import sys, os, json, collections
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, sys.argv[2]]
import own, ref
K = collections.Counter(); keys = set()
for l in open(sys.argv[3] + "/HUNDRED.jsonl"):
    r = json.loads(l); d = r["document"]; keys.add(d["start"]); c, out, err = ref.run(sys.argv[1], d, r["observer"])
    K[r["observer"], r["size"], "stop" if d["context"]["schedule"] != "no-external-interruption" else "grant %s" % d["grant"].get("C", "-") if d["grant"] != dict(W=10000, C=10000) else "plain", "exit %d" % c if c else "pre-entry" if b'"kind":"pre-entry"' in out else own.observe(out) == own.predict(d, r["observer"])] += 1
print("distinct", len(keys)); [print(k, v) for k, v in sorted(K.items(), key=str)]
