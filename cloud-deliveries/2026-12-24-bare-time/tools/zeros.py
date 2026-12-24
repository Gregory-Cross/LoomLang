"""How much of the time stands at `rep stos`, by which GCC -O0 clears a small structure, and at the instruction behind it. argv: perf, folder, functions"""
import os, pathlib, re, subprocess, sys
S = pathlib.Path(os.environ["S"]); perf, folder, funcs = sys.argv[1], S/sys.argv[2], sys.argv[3].split(",")
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import sort as T
for p in sorted(folder.glob("*.data")):
    c = T.read(p.with_suffix(".txt")); total = sum(c.values()); share = 0; row = []
    for f in funcs:
        n = c[("program", f)]; out = subprocess.run([perf, "annotate", "-i", str(p), "--stdio", "-s", f], capture_output=True, text=True).stdout.splitlines()
        lines = [(float(m[1] or 0), m[2]) for l in out if (m := re.match(r"\s+([\d.]+)?\s*:\s+[0-9a-f]+:\s+(.*)", l))]
        s = sum(v + (lines[i + 1][0] if i + 1 < len(lines) else 0) for i, (v, t) in enumerate(lines) if t.startswith("rep stos")); share += s * n / total; row.append("%s %.0f" % (f, s))
    print(p.stem, "%.1f %% of the run" % share, "| of each function:", ", ".join(row))
