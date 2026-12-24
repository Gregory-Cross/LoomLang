import sys, json, subprocess, kit
from kit import L
for m, shape in [(99_990, "flat"), (100_010, "flat"), (33_000, "list"), (34_000, "list")]:
    import programs
    v = tuple(range(m)) if shape == "flat" else programs.deep(list(range(m)))
    d = kit.raw(kit.start({"m": (("x",), ("len", "x"))}, "m", v, 99, 99, {"list": 2}))
    p = subprocess.run([sys.argv[1], "LL/t", "ordinary", "program-stdin", str(len(d))], input=d, capture_output=True)
    print(m, shape, len(d), "bytes, exit", p.returncode, p.stderr.decode().strip()[:160], p.stdout.splitlines()[-1][-60:] if p.stdout else "")
