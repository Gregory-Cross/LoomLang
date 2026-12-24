"""take_out.py TREE: takes each part of print_image, and each of its calls, out in turn; the kept test must fail each time."""
import re, shutil, subprocess, sys, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
T = Path(sys.argv[1]); C = "compiler/m2/machine/calls.py"; E = "compiler/m2/machine/a1_emit.py"
t = (T / C).read_text(); body = t[t.index("def print_image("):t.index("def choice_faults(")]
req = [l for l in body.splitlines() if l.strip().startswith("require(") and "late lines" not in l]
swaps = [(C, l, re.match(r" *", l)[0] + "pass") for l in req]
swaps += [(C, l, re.sub(r"(?m)^( *)\S.*", r"\1pass", l)) for l in t.splitlines() if l.strip().startswith("print_image(")]
swaps += [(E, l, "    pass") for l in (T / E).read_text().splitlines() if "calls.print_image(" in l]
swaps += [(C, 'image[21] == str(len(names.choices))', "True"), (C, 'image[23] == str(len(names.spoiled))', "True"), (C, 'c_value(image[29]) == screened', "True"),
          (C, 'image[26] == ("first" if copies else "NULL")', "True"), (C, "[entry, binder], \"Print image entry\"", "[entry, c_value(image[3])], \"Print image entry\""), (C, "[entry, binder], \"Print image entry\"", "[c_value(image[2]), binder], \"Print image entry\"")]
def one(x):
    file, a, b = x
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(T / "compiler", Path(d) / "compiler", ignore=shutil.ignore_patterns("__pycache__", "tests"))
        p = Path(d) / file; s = p.read_text(); assert s.count(a) == 1, (s.count(a), a); p.write_text(s.replace(a, b))
        q = subprocess.run([sys.executable, "-B", str(Path(d) / "compiler/m2/development/writer_refusal.py")], capture_output=True, text=True)
        return ("seen   " if q.returncode == 1 and "late word" in q.stdout else "NOT SEEN") + f" {a.strip()[:150]} | {q.stdout.strip().splitlines()[-1] if q.stdout else q.stderr[-200:]}"
with ThreadPoolExecutor(4) as e: print(*e.map(one, swaps), sep="\n")
