"""python3 -B causes.py: what is short-lived in the patched image: longest line of a record, and one wide number against eight."""
import json, subprocess, os
from programs import doc, start, plain, L, BIG; from bench import S
def run(d, env={}):
    b = json.dumps(d).encode(); p = subprocess.run([S+"rss", S+"ocaml-patched/evaluator", "alive/t", "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True, env={**os.environ, **env})
    return max(map(len, p.stdout.split(b"\n"))), p.stderr.decode().split("\n")[-2]
def wide(n, k):
    s = {}
    for j in range(k): s |= {f"s{j}": ["prim", "add", [f"a{j}", f"b{j}"]], f"a{j}": L("main", "x"), f"b{j}": L("main", "x")}
    d = start({"main": plain("r", r=["length", "t"], t=["tuple", [f"s{j}" for j in range(k)]], **s)}, 2**n - 1, W=BIG, C=BIG); d["context"]["descriptors"]["profile"] = "a3b-pair"; return d
for n in (100, 200, 400): print("D2", n, "waiting: longest line, KB ms code", *run(doc("D2", n)))
for n in (100, 200): print("D1", n, "waiting: longest line, KB ms code", *run(doc("D1", n)))
for n in (400, 1600): print("B2", n, "turns: longest line, KB ms code", *run(doc("B2", n)))
for k in (0, 1, 8, 32):
    for n in (8192, 16384): print("wide", k, "sums of", n, "digits: longest line, KB ms code (o=20)", *run(wide(n, k), {"OCAMLRUNPARAM": "o=20"}))
