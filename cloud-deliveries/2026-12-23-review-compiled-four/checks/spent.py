"""Writes starts/spent.json: more than 2^32 work is spent before the shift. spent.py: the digest of the image's record in TREE. The evaluator needs some minutes for it (probes.py whole)."""
import hashlib, sys, rc
from last import program
raw = program(dict(d=(["p"], ["let", ["and", ["mul", "p", "p"], 1], lambda t: ["shl", t, 2**30]])), n=2**66000 - 1, W=4357840814, C=10**6)
open(rc.HERE.parent / "starts/spent.json", "wb").write(raw + b"\n"); image, _ = rc.build(raw, "production"); code, out, err, live, _ = rc.run(image, rc.offer(raw, "ordinary")); print(code, len(out), hashlib.sha256(out).hexdigest(), b"work_certificate" in out)
