"""A loop with a constant amount alive, in the assembled evaluator with L. python3 -B grow.py RSS EVALUATOR...
RSS is tools/memory/rss.c, compiled (gcc -static -O2). The record is thrown away."""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from alive import Run
from write import program

loop = {"main": (("x",), ("call", "f", "x", 0)), "f": (("n", "a"), ("of", ("compare", "n", 0), "order", {1: ("e", "a")}, ("call", "f", ("sub", "n", 1), ("divmod", ("v", 9), 2))))}
def peak(job):
    image, n = job
    doc = program(loop, n, 60)              # L = 60 is enough whatever n
    b = json.dumps(doc).encode()
    p = subprocess.run([sys.argv[1], image, "alive/t", "ordinary", "program-stdin", str(len(b))], input=b, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    kb, _, code = p.stderr.split()[-3:]
    return int(kb) if code == b"0" else f"exit {code}"
print("largest_alive at 100 and 1000 turns:", *[Run(program(loop, n)).run().largest for n in (100, 1000)])
N = [250, 1000, 4000, 8000]
for image in sys.argv[2:]:
    with ThreadPoolExecutor(4) as pool: print(image.split("/")[-2], dict(zip(N, pool.map(peak, [(image, n) for n in N]))), "KB")
