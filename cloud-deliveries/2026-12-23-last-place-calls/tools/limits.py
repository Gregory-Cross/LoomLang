"""limits.py : how many calls may wait, with drivers and without, and how wide a definition's frame may get (mingw -O0). Environment as for compare.py."""
import json, os, sys
sys.path.insert(0, os.environ["LOOM_CHECKS"])
import lab
from draw import define, L, V
from keep import start, main, CALL, MORE, LESS, FIELD
WAIT = lambda n: start("w%d" % n, n, 10**7, 10**7, d=main(CALL("f", V("p"), L("zero"))), f=define("f", ["n", "s"], MORE(("add", CALL("f", LESS, V("s")), L("one")), V("s"))))
THROUGH = lambda n: start("t%d" % n, n, 10**7, 10**7, d=main(CALL("f", V("p"), L("zero"))), f=define("f", ["n", "s"], MORE(CALL("g", V("s"), V("n")), V("s"))), g=define("g", ["s", "n"], ("add", CALL("f", LESS, V("s")), L("one"))))
for name, make in (("waits for itself", WAIT), ("waits through a driver", THROUGH)):
    seen = {n: lab.judge(lab.raw(make(n)), lab.text(lab.raw(make(n))), ("ordinary",))["ordinary"] for n in (61, 62, 63, 64)}
    print(json.dumps({name: seen}))


def width(m):
    """The frame of `root` in mingw for an entry that builds a tuple of m equal reads."""
    import subprocess, tempfile
    from pathlib import Path
    raw = lab.raw(start("wide", 1, d=main(("tuple", [V("p") for _ in range(m)]))))
    units, _ = lab.a1_bundle.bundle(raw, "production", None, 0)
    with tempfile.TemporaryDirectory() as t:
        for n, b in units.items():
            Path(t, n).write_bytes(b)
        subprocess.run(["x86_64-w64-mingw32-gcc", "-std=c11", "-O0", "-fno-inline", "-fstack-usage", "-S", "program.c"], cwd=t, check=True)
        return next(int(x.split("\t")[1]) for x in Path(t, "program.su").read_text().splitlines() if x.split("\t")[0].endswith(":root"))


low, high = 1, 400
while high - low > 1:
    m = (low + high) // 2
    low, high = (m, high) if width(m) < lab.a1_bundle.PROBE_BOUNDARY else (low, m)
print(json.dumps({"widest tuple of reads in one definition whose frame the build takes": low, "bytes": [width(low), width(high)]}))
