"""The two streams of a long start by an evaluator: bytes, SHA-256, records. usage: long_digests.py EVALUATOR START.json"""
import hashlib, json, subprocess, sys
raw = open(sys.argv[2], "rb").read(); d = json.loads(raw)
for o in ("ordinary", "linked-exact"):
    p = subprocess.Popen([sys.argv[1], d["batch"]+"/"+d["start"], o, "program-stdin", str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE); p.stdin.write(raw); p.stdin.close(); h = hashlib.sha256(); n = k = 0
    while b := p.stdout.read(1 << 20): h.update(b); n += len(b); k += b.count(b"\n")
    print(d["start"], o, n, h.hexdigest(), k, "exit", p.wait(), flush=True)
