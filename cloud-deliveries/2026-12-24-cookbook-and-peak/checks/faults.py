#!/usr/bin/env python3
"""Planted faults, one at a time, each in a copy: python3 -B faults.py TREE BUILD FOLDER_OF_STARTS. Each must be noticed by the test beside it."""
import pathlib, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
tree, build, starts = map(pathlib.Path, sys.argv[1:]); here = pathlib.Path(__file__).resolve().parent
AL, APP, PG = "playground/alive.js", "playground/app.js", "docs/start/PATTERNS.md"
def pages(t):
    s = (t / "docs/start/check_pages.py").read_text(encoding="utf-8").replace("__file__", repr(str(t / "docs/start/check_pages.py"))); i = s.index("text = {p:")
    s = s[:i] + 'PAGES = ["docs/start/PATTERNS.md"]\n' + s[i:]
    s = s.replace("    for page in PAGES:\n", f"    type_in('git clone x'); at = here; shutil.copytree({str(build)!r}, top / 'loom-linux')\n    for page in PAGES:\n", 1)
    return ["python3", "-B", "-c", s]
hand = lambda t: ["node", str(t / "playground/test/alive.mjs")]
page = lambda t: ["node", str(here / "page.cjs"), str(t / "playground/index.html"), str(here / "rows.cjs"), str(starts), "wide"]
ten = lambda t: ["python3", "-B", str(here / "ten.py"), str(t / "playground"), *map(str, sorted(starts.glob("t-*.json")))]
F = [("none", None, "", "", hand), ("none", None, "", "", page), ("none", None, "", "", ten), ("none", None, "", "", pages),
 ("B1 a variable of a rule isn't held", AL, "            this.hold(value);\n            names.push(value);", "            names.push(value);", hand),
 ("B2 the last of equal peaks", AL, "sum > this.peak)", "sum >= this.peak)", ten),
 ("B3 the curve takes the first step of each column, not the greatest", APP, "if (shown.sum(i) > shown.sum(best)) best = i;", ";", page),
 ("B4 the box the wrong way round", APP, '$("goes").checked ? count.goes : count.stays', '$("goes").checked ? count.stays : count.goes', page),
 ("B5 a stopped run has simply a peak", AL, '"Peak up to where the run stopped"', '"Peak"', hand),
 ("A1 a price on the page is off by one", PG, "448 work", "449 work", pages),
 ("A2 the choice of 02 the wrong way round", "docs/start/patterns/02-choose.json", '[[0, "t2"]]', '[[2, "t2"]]', pages),
 ("A3 a line on the page that isn't in the file", PG, '"found": ["case", "option", 1, "i3"]', '"found": ["case", "option", 0, "i3"]', pages),
 ("A4 a file without rows", PG, "| `03-two-inputs.json` | `⟨5,17⟩` | `0` | 54 work, 1 construction |\n", "", pages)]
def one(f):
    name, file, a, b, test = f
    with tempfile.TemporaryDirectory() as d:
        t = pathlib.Path(d) / "t"; shutil.copytree(tree, t, ignore=shutil.ignore_patterns(".git", "lean", "compiler"))
        if file:
            x = (t / file).read_text(encoding="utf-8")
            if x.count(a) != 1: return False, f"NOT PLANTED {name}: {x.count(a)}"
            (t / file).write_text(x.replace(a, b), encoding="utf-8")
        r = subprocess.run(test(t), capture_output=True, text=True, timeout=110); out = (r.stdout + r.stderr).splitlines()
        saw = r.returncode != 0 or any("DIFFERS" in x for x in out); ok = saw == bool(file)
        say = next((x for x in out if re.search("WRONG|DIFFERS|PATTERNS.md:|Error", x)), out[-1] if out else "")
        return ok, f"{'ok   ' if ok else 'WRONG'} {name}: {'noticed: ' + say[:170] if saw else 'passes: ' + out[-1][:100]}"
with ThreadPoolExecutor(3) as pool: got = list(pool.map(one, F))
print("\n".join(x for _, x in got)); print(sum(o for o, _ in got), "of", len(got), "as they should be"); sys.exit(not all(o for o, _ in got))
