"""plant.py REPOSITORY: ten ways in which the page on proving grows old, each in a copy; check_page.py must notice each. ../loom-linux stands beside it."""
import shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(sys.argv[1]).resolve(); V = "docs/start/prove/"
F = [("nothing is changed", "docs/start/PROVE.md", "Result: 16", "Result: 16"),
     ("the page prints another price", "docs/start/PROVE.md", "Paid in all: 638 work", "Paid in all: 639 work"),
     ("the program gives another number", V + "square.json", '"arg": 4', '"arg": 5'),
     ("the program does something else", V + "square.json", '["n3", "n4"]', '["n3", "one2"]'),
     ("the theorem on the page is an older one", "docs/start/PROVE.md", "r=n*n := by", "r=n*n+0 := by"),
     ("a theorem has another name", V + "SquareProof.lean", "enough", "enoughAllowance"),
     ("a proof is missing", V + "SquareProof.lean", "  exact (Option.some.inj hv).symm", "  sorry"),
     ("the generator writes another equation", V + "generate.py", "(vs : List Value)", "(ws : List Value)"),
     ("a link leads nowhere", "docs/start/PROVE.md", "](RUN.md)", "](RUNNING.md)"),
     ("a mistake is mended wrongly", V + "MISTAKES.md", "write `exact value_of_run h hr`", "write `exact value_of_run h`"),
     ("a tool of the proof folder has another name", "reference/lean/E3-shelf/Shelf/Meaning.lean", "value_of_run", "value_from_run")]
def one(f):
    title, file, old, new = f
    with tempfile.TemporaryDirectory() as t:
        d = Path(t) / "LoomLang"; shutil.copytree(R, d, ignore=shutil.ignore_patterns(".git", ".lake")); shutil.copytree(R.parent / "loom-linux", Path(t) / "loom-linux")
        g = d / file; s = g.read_text(encoding="utf-8"); assert old in s, title; g.write_text(s.replace(old, new), encoding="utf-8")
        p = subprocess.run([sys.executable, "-B", d / V / "check_page.py"], capture_output=True, text=True, encoding="utf-8")
        return f"{'noticed' if p.returncode else 'passes'}: {title}: {(p.stdout + p.stderr).splitlines()[0][:110]}"
with ThreadPoolExecutor(2) as ex:
    for l in ex.map(one, F): print(l, flush=True)
