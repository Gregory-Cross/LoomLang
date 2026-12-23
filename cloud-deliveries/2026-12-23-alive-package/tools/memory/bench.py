"""python3 -B bench.py [ocaml|rust|try]... : peak memory of growing runs, answers thrown away, 2 processes at once.
Prints one line per run to stdout, then per family and image the slopes. Peak = ru_maxrss of the evaluator itself,
from the small static launcher rss.c, so this Python process sets no floor."""
import json, os, subprocess, sys, concurrent.futures as F, time
from programs import doc, cells
S = os.path.dirname(os.path.abspath(__file__)) + "/"
OCAML = dict(A=(250,500,1000,2000,4000), B1=(200,400,800,1600,3200), B2=(200,400,800,1600,3200), B2r=(200,400,800,1600,3200),
             C1=(1024,2048,4096,8192,16384), C2=(5,10,20,40,80), D1=(20,40,80,160,320), D2=(50,100,200,400,800))
RUST = dict(A=(10**4,10**5,10**6,4*10**6,10**7), B1=(50000,100000,200000,400000,800000), B2=(50000,100000,200000,400000,800000), B2r=(50000,100000,200000,400000,800000),
            C1=(32768,65536,131072,262144,524288), C2=(250,500,1000,2000,4000), D1=(50000,100000,200000,400000,800000), D2=(50000,100000,200000,400000,800000))
IMAGES = {"rust": ("rust-target", RUST, {}), "try": ("rust-target-try", RUST, {}), "main": ("ocaml-main", OCAML, {}), "main o=20": ("ocaml-main", OCAML, {"OCAMLRUNPARAM": "o=20"}),
          "patched": ("ocaml-patched", OCAML, {}), "patched o=20": ("ocaml-patched", OCAML, {"OCAMLRUNPARAM": "o=20"})}
def run(job):
    name, fam, n = job; img, _, env = IMAGES[name]; b = DOCS[fam, n]
    a = [S + img + "/release/loom-e3"] if img.startswith("rust") else [S + img + "/evaluator", "alive/t", "ordinary", "program-stdin", str(len(b))]
    p = subprocess.run([S + "rss", *a], input=b, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env={**os.environ, **env})
    kb, ms, code = map(int, p.stderr.decode().split("\n")[-2].split()); assert code == 0, (job, p.stderr[:300])
    return job, kb, ms
def fit(xs, ys):
    mx, my = sum(xs)/len(xs), sum(ys)/len(ys)
    return sum((x-mx)*(y-my) for x, y in zip(xs, ys)) / sum((x-mx)**2 for x in xs)
if __name__ == "__main__":
    names = [n for n in IMAGES if not sys.argv[1:] or n in sys.argv[1:]]
    t = time.time()
    jobs = [(n, f, k) for n in names for f, ks in IMAGES[n][1].items() for k in ks]
    DOCS = {(f, k): json.dumps(doc(f, k)).encode() for _, f, k in jobs}
    with F.ThreadPoolExecutor(2) as e: got = {j: (kb, ms) for j, kb, ms in e.map(run, jobs)}
    for tool in (["./nop"], ["./nopdyn"]): print("launcher with", tool, subprocess.run([S+"rss", S+tool[0]], stderr=subprocess.PIPE).stderr.decode().split()[0], "KB")
    for f in OCAML:
        for n in names:
            ks = IMAGES[n][1][f]; ys = [got[n, f, k][0] for k in ks]
            cs = [cells(f, k) for k in ks]; xs = list(ks) if f == "A" else [c + i for c, i in cs]
            print(f"{f:<4}{n:<14}", "turns" if f == "A" else "L+I", *xs, "| KB", *ys, "| ms", *(got[n, f, k][1] for k in ks),
                  f"| fit {1024*fit(xs, ys):.1f} last two {1024*(ys[-1]-ys[-2])/(xs[-1]-xs[-2]):.1f} bytes per", "turn" if f == "A" else "cell", flush=True)
    print(f"{time.time()-t:.0f} s")
