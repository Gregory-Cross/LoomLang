"""python3 -B more.py: larger sizes for the patched image, and one wide number against several."""
import json, subprocess, os, concurrent.futures as F
from programs import doc, cells; from bench import S, fit
def run(a):
    img, fam, n, o = a; b = json.dumps(doc(fam, n)).encode()
    return subprocess.run([S+"rss", S+img+"/evaluator", "alive/t", "ordinary", "program-stdin", str(len(b))], input=b, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env={**os.environ, **o}).stderr.decode().split("\n")[-2]
O = [{}, {"OCAMLRUNPARAM": "o=20"}]
J = [("ocaml-patched", f, n, o) for f, ns in (("B1", (6400, 12800)), ("B2", (6400, 12800)), ("D2", (600, 1200))) for n in ns for o in O]
with F.ThreadPoolExecutor(2) as e:
    for j, r in zip(J, e.map(run, J)): print(*j, "L+I", sum(cells(j[1], j[2])), "KB ms code", r, flush=True)
