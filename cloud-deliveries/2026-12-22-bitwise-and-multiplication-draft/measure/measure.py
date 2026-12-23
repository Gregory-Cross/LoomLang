"""Work of the machine against units paid. Run alone on an idle machine: python3 -B measure.py FOLDER [gcc|clang]. Writes results-COMPILER.json."""
import json
from pathlib import Path
import platform
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "check"), str(HERE.parent / "cases")]
import build
from pages import OPS

NAMES = [*OPS, None, None, None, "add", "sub"]
SIZES = [1, 2, 4, 10, 30, 100, 300, 1000, 3000, 10000]


def jobs():
    n = NAMES.index
    for k in SIZES:
        yield "equal lengths", "mul", (n("mul"), k, k, 0)
        yield "by one word", "mul", (n("mul"), k, 1, 0)
        yield "by half the length", "divmod", (n("divmod"), 2 * k, k, 0)
        yield "equal lengths", "divmod", (n("divmod"), k, k, 0)
        yield "by one word", "divmod", (n("divmod"), k, 1, 0)
        yield "by a longer one", "divmod", (n("divmod"), k, k + 1, 0)
        yield "by 0", "shl", (n("shl"), k, 0, 0)
        yield "by 1", "shl", (n("shl"), k, 0, 1)
        yield "1 word by 32k-1", "shl", (n("shl"), 1, 0, 32 * k - 1)
        yield "1 word by a power of two", "shl", (n("shl"), 1, 0, 1 << (32 * k).bit_length() - 1)
        yield "by 0", "shr", (n("shr"), k, 0, 0)
        yield "by 1", "shr", (n("shr"), k, 0, 1)
        yield "by all but one", "shr", (n("shr"), k, 0, 32 * k - 1)
        for op in ("and", "or", "xor", "add", "sub"):
            yield "equal lengths", op, (n(op), k, k, 0)
        yield "with one word", "and", (n("and"), k, 1, 0)
        yield "with one word", "or", (n("or"), k, 1, 0)


if __name__ == "__main__":
    compiler = sys.argv[2] if len(sys.argv) > 2 else "gcc"
    program = build.build(Path(sys.argv[1]) / ("bench-" + compiler), compiler, ["-O2"], driver="../measure/bench.c", name="bench")
    them = list(jobs())
    made = subprocess.run([str(program)], input="".join("%d %d %d %d\n" % j[2] for j in them), capture_output=True, text=True, check=True).stdout.splitlines()
    assert len(made) == len(them)
    rows = []
    for (shape, op, job), line in zip(them, made):
        _, a, b, units, built, ns, loops = line.split()
        rows.append(dict(op=op, shape=shape, a=int(a), b=int(b), units=int(units), built=int(built), ns=float(ns), units_per_ns=round(int(units) / float(ns), 3)))
    cpu = next((l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), platform.machine())
    version = subprocess.run([compiler, "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    (HERE / ("results-%s.json" % compiler)).write_text(json.dumps(dict(compiler=version, flags="-O2", cpu=cpu, rows=rows), indent=0) + "\n")
    shapes = {}
    for r, (_, _, job) in zip(rows, them):
        shapes.setdefault((r["op"], r["shape"]), []).append(r["units_per_ns"])
    print("units paid per ns, k =", *SIZES)
    for key, them in shapes.items():
        print("%-7s %-25s" % key, " ".join("%8.2f" % v for v in them))
