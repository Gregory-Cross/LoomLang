"""size.py OLD NEW KIND [N...]: one document of size N for each reader, old new new old; exit, ms and MB. Without N: the largest N that each reader survives, by halving."""
import json, os, resource, statistics, subprocess, sys, tempfile, time
old, new, kind = sys.argv[1:4]
ctx = {"admission": "a", "admission_map": "m", "build": "b", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "p", "schedule": "no-external-interruption", "scope": "serial-root"}
def doc(n):
    sites, pool, extra, offer = {"a": ["local", "main.x"]}, {"z": 0}, "b", "z"; root = "a"
    if kind == "array": extra = [1] * n
    elif kind == "string": extra = "a" * n
    elif kind == "lets":
        sites = {f"s{i}": ["let", f"v{i}", f"s{i+1}"] for i in range(n)}; sites.update({f"v{i}": ["local", "main.x"] for i in range(n)}); sites[f"s{n}"] = ["local", "main.x"]; root = "s0"
    elif kind == "lengths":
        sites = {f"s{i}": ["length", f"s{i+1}"] for i in range(n)}; sites[f"s{n}"] = ["local", "main.x"]; root = "s0"
    elif kind == "wide": sites = {f"v{i}": ["local", "main.x"] for i in range(n)}; sites["a"] = ["tuple", list(sites)]
    elif kind == "chain":
        pool = {"p0": 0}; pool.update({f"p{i}": ["tuple", [f"p{i-1}"]] for i in range(1, n)}); offer = f"p{n-1}"
    elif kind == "chainback":
        pool = {f"p{i}": ["tuple", [f"p{i+1}"]] for i in range(n)}; pool[f"p{n}"] = 0; offer = "p0"
    elif kind == "pool": pool = {f"p{i}": i for i in range(n)}; offer = "p0"
    d = {"batch": extra, "start": "s", "context": ctx, "pool": pool, "admissions": {"i": offer}, "offered": ["i"], "grant": {"W": 9, "C": 9}, "declarations": [], "program": {"entry": "main", "definitions": {"main": {"parameters": ["x"], "root": root, "sites": sites}}}, "selection": ["main", root, 1], "builtin_pool": []}
    return json.dumps(d, separators=(",", ":")).encode()
def run(b, n):
    with tempfile.NamedTemporaryFile() as f:
        x = doc(n); f.write(b"%d\n" % len(x) + x + b"\n"); f.flush()
        try: p = subprocess.run([b, f.name, "short"], capture_output=True, timeout=100)
        except subprocess.TimeoutExpired: return "over 100 s", 0, ""
        t = p.stderr.split()
        return p.returncode, (int(t[-1]) / 1e6 if p.returncode == 0 else 0), p.stdout.decode()[:70].strip()
if sys.argv[4:]:
    for n in map(int, sys.argv[4:]):
        r = [run(b, n) for b in (old, new, new, old)]
        print(kind, n, "old", r[0][0], round(r[0][1], 1), round(r[3][1], 1), "new", r[1][0], round(r[1][1], 1), round(r[2][1], 1), "same" if r[0][::2] == r[1][::2] else "DIFFERENT", r[1][2], flush=True)
else:
    for name, b in (("old", old), ("new", new)):
        n = 1000
        while run(b, n)[0] == 0: n *= 2
        lo, hi, why = n // 2, n, run(b, n)[0]
        while hi - lo > lo // 50:
            m = (lo + hi) // 2; r = run(b, m)[0]
            if r == 0: lo = m
            else: hi, why = m, r
        print(kind, name, "last that ends well", lo, "first that doesn't", hi, "exit", why, flush=True)
