"""starts0333.py DELIVERY OUT: writes the 145 starts of 0333 as files, each checked against its digest. Runs nothing of the delivery."""
import base64, collections, gzip, hashlib, json, os, sys
d, w = sys.argv[1:]
raw = b""
for c in json.load(open(d + "/ARCHIVE-INDEX.json"))["starts-bank.jsonl"]["chunks"]:
    b = open(d + "/" + c["path"], "rb").read(); assert hashlib.sha256(b).hexdigest() == c["sha256"]
    raw += gzip.decompress(base64.b64decode(b), )
os.makedirs(w, exist_ok=True); labels = collections.Counter()
for line in raw.decode().split("\n"):
    if line:
        r = json.loads(line); t = base64.b64decode(r["raw_b64"])
        assert hashlib.sha256(t).hexdigest() == r["sha256"] and r["id"].replace("-", "").isalnum()
        x = json.loads(t)["context"]["descriptors"]; labels[x["canonical"], x["hash"], x["profile"]] += 1
        open(w + "/" + r["id"] + ".json", "wb").write(t)
print(sum(labels.values()), dict(labels))
