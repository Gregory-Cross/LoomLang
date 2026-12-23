"""What the C text looks like to the repository's own readers of source and machine code, for several copies of the repository. python3 -B forms.py TOOLS REPO...
1. compiler/m2/development/c_forms.py on the bundles of G28 (edition 3) and AW02c (edition 1). Needs pycparser 3.12, as that file says. One change for Linux: this gcc with the header stand-ins.
2. The shapes of the instructions of m1_records.c (this gcc, -O0): those that no copy before it had. The build's assembly reader knows a closed list of forms."""
import collections, os, re, subprocess, sys, tempfile
from pathlib import Path
TOOLS = Path(sys.argv[1]).resolve() / "compiled"
if len(sys.argv) > 3:
    for r in sys.argv[2:]: print(r.rstrip("/").split("/")[-1], flush=True); subprocess.run([sys.executable, "-B", __file__, sys.argv[1], r], check=True)
    sys.exit()
sys.path[:0] = [str(TOOLS)]; import linux_images
repo = Path(sys.argv[2]).resolve(); A = linux_images.load(repo); import a1_bundle, c_forms as F
gcc = A.TOOLS[0][0]; F.TOOLS = ((gcc, None),); F.pinned = lambda: True; os.environ["SystemRoot"] = "/"
F.FLAGS = (*F.FLAGS, "-isystem", str(TOOLS / "include"))
sys.path[:0] = [str(repo / "compiler/m2/machine/reader"), str(repo / "compiler/m1/machine")]; import production_assembly as R
def known(op): return op in R._CONDITIONAL or op in R._SSE_MOVES or op in R._ALIASES or op in R._PLAIN or op[-1] in R._SUFFIX and op[:-1] in R._BASE_OPS
for what, f in (("E3", "editions/E3/mixed/G28.json"), ("E1", "frozen/A1/addenda/AW02c/starts/AW02c.json")):
    for mode in ("production", "development"):
        units, _ = a1_bundle.bundle((repo / "compiler/m2" / f).read_bytes(), mode, None, 160 if mode == "development" else 0)
        hits = F.scan(units); print("  c_forms", what, mode, "by sort", dict(collections.Counter(h[2] for h in hits)), "; in m1_records.c:", [h for h in hits if h[0] == "m1_records.c"][:6])
        with tempfile.TemporaryDirectory() as d:
            for n, b in units.items(): (Path(d) / n).write_bytes(b)
            s = subprocess.run([str(gcc), *F.FLAGS, "-S", "-o", "-", "m1_records.c"], cwd=d, capture_output=True, text=True, check=True).stdout
        a = s.index("\nstring:") if "\nstring:" in s else s.index("string:"); body = s[a:s.index(".cfi_endproc", a)]
        shape = lambda l: re.sub(r"%[er]bp|%r[a-z0-9]+", "R", re.sub(r"-?\d+\(", "N(", re.sub(r"\$-?\d+", "$N", re.sub(r"\.L\w+|\w+\(%rip\)", "L", l.strip()))))
        rest = {shape(l) for l in (s[:a] + s[a + len(body):]).splitlines() if re.match(r"\s+[a-z]", l)}
        mine = [l for l in body.splitlines() if re.match(r"\s+[a-z]", l)]
        print("  string:", len(mine), "instructions; shapes seen nowhere else in the unit:", sorted({shape(l) for l in mine} - rest), "; opcodes that the assembly reader refuses:", sorted({l.split()[0] for l in mine if not known(l.split()[0])}))
