"""The JSON printed on pages 23 and 24 (between ~~~), run as a visitor would."""
import re, sys, subprocess, pathlib, tempfile, os
root = pathlib.Path(sys.argv[1]).resolve(); bad = 0
for n in ("23-refutation", "24-never-negative"):
    t = (root / f"examples/{n}/README.md").read_text(); bs = re.findall(r"~~~json\n(.*?)~~~", t, re.S); assert len(bs) == 1
    with tempfile.NamedTemporaryFile("w", suffix=".json") as f:
        f.write(bs[0]); f.flush(); o = subprocess.run([sys.executable, "-B", "examples/run.py", n, "--input", f.name, "--evaluator", sys.argv[2]], cwd=root, capture_output=True, text=True).stdout
    ok = "Result: 1 " in o and o.strip().endswith("shown") and "not shown" not in o; bad += not ok; print("ok" if ok else "BAD", o.strip().split("|", 1)[-1])
sys.exit(bad)
