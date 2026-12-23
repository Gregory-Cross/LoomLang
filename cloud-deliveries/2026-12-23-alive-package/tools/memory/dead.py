import json, subprocess, sys
from programs import *; from bench import S
def go(img, d):
    b = json.dumps(d).encode()
    a = [S + img + "/release/loom-e3"] if img.startswith("rust") else [S + img + "/evaluator", "alive/t", "ordinary", "program-stdin", str(len(b))]
    return subprocess.run([S+"rss", *a], input=b, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE).stderr.decode().split("\n")[-2]
imgs = sys.argv[1:]
for f, k, ns, os_ in (("E", 1, (5000, 20000, 80000), (50, 100, 200)), ("E", 200, (5000, 20000, 80000), (50, 100, 200)), ("F", 64, (5000, 20000, 80000), (50, 100, 200)), ("F", 8192, (5000, 20000, 80000), (20, 40, 80))):
    for i in imgs:
        for n in ns if i.startswith("rust") else os_:
            d = doc_dead(f, n, k); m = Run(doc_dead(f, 100, k)).run().largest - Run(doc_dead(f, 50, k)).run().largest
            print(f, "k", k, i, "waiting", n, "cells per level", m/50, "KB ms code", go(i, d), flush=True)
