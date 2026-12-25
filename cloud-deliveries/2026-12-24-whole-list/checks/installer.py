#!/usr/bin/env python3
"""Does apply.py put in what it should, and stop where it should?  python -B installer.py SOURCE EMPTY_FOLDER CLONE_WITHOUT CLONE_WITH_ALL

SOURCE has main at the commit of plan.json, CLONE_... are those of choices.py. Six choices are installed and compared file by file with what choices.py puts
together; then ten faults are planted, each must end in STOP with the right words. Four at a time, about a minute."""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import apply
SOURCE, OUT, NONE, ALL = map(Path, sys.argv[1:5])
plan = json.loads((HERE / "plan.json").read_text(encoding="utf-8"))
GIT = ["git", "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "-c", "core.autocrlf=false"]


def run(name, *args, tool=HERE, source=SOURCE):
    p = subprocess.run([sys.executable, "-B", str(tool / "apply.py"), str(source), str(OUT / name), *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
    return p.returncode, p.stdout


def files(d):
    return {f: (d / f).read_bytes() for f in subprocess.run(["git", "ls-files", "-z"], cwd=d, stdout=subprocess.PIPE).stdout.decode("utf-8").split("\0") if f}


none, full = files(NONE), files(ALL)


def choice(yes, no=""):
    got = apply.answers(plan, yes, no)
    code, said = run("c" + yes.replace(",", "") + ("-" + no if no else ""), "--rehearse", "--yes", yes, "--not", no)
    if code:
        return False, f"{yes} without {no or 'nothing'}: {said[-300:]}"
    want = dict(none)
    for x in got:
        if plan["parts"][x]["sha256"]:
            for line in (HERE / "owner" / (plan["parts"][x]["name"] + ".patch")).read_text(encoding="utf-8").split("\n"):
                if line.startswith("diff --git a/"):
                    f = line.rsplit(" b/", 1)[1]
                    want[f] = full[f]
    for f in plan["pages"]:
        raw = apply.page(f, set(got))
        want.pop(f, None)
        if raw is not None:
            want[f] = raw
    have = files(OUT / ("c" + yes.replace(",", "") + ("-" + no if no else "")))
    return have == want, f"yes to {yes}, without {no or 'nothing'}: {len(have)} files, {sum(have.get(f) != want.get(f) for f in {*have, *want})} other than computed"


def copy(name, change):                          # a changed copy of this delivery
    d = OUT / ("tool-" + name)
    d.mkdir()
    for x in ("series", "owner", "pages"):
        shutil.copytree(HERE / x, d / x)
    for x in ("apply.py", "plan.json"):
        shutil.copy(HERE / x, d / x)
    change(d)
    return d


def main_with(name, change):                     # a changed source
    d = OUT / ("src-" + name)
    subprocess.run([*GIT, "clone", "-q", str(SOURCE), str(d)], check=True)
    change(d)
    subprocess.run([*GIT, "add", "-A"], cwd=d, check=True); subprocess.run([*GIT, "commit", "-qm", "x"], cwd=d, check=True)
    return d


def swap(f, a, b):
    raw = f.read_bytes()
    assert a in raw, (f, a)
    f.write_bytes(raw.replace(a, b, 1))


def fault(name, words, args=("--rehearse", "--yes", "all"), tool=None, source=None):
    code, said = run("f-" + name, *args, tool=copy(name, tool) if tool else HERE, source=main_with(name, source) if source else SOURCE)
    last = [x for x in said.split("\n") if x.startswith("STOP")][:1] or [said.strip()[-200:]]
    return code == 1 and words in last[0], f"{name}: {last[0][:170]}"


JOBS = [lambda c=c: choice(*c) for c in (("1",), ("1,9",), ("1,3,8,25",), ("1,3,4,6,7", "21,23"), ("1,2,5,8",), ("all", "2,9,24"))] + [lambda f=f: fault(*f[0], **f[1]) for f in (
    (("4 without 3", "needs 3"), dict(args=("--rehearse", "--yes", "1,4"))), (("5 without 1", "needs 1"), dict(args=("--rehearse", "--yes", "5"))),
    (("no such question", "there is no question"), dict(args=("--rehearse", "--yes", "1,k"))),
    (("not frozen yet", "there is no compiler/m2/editions/E4/FREEZE.md"), dict(args=("--yes", "1"))),
    (("line ends of a patch", "its digest differs"), dict(tool=lambda d: (d / "series/22-links-to-headings.patch").write_bytes((d / "series/22-links-to-headings.patch").read_bytes().replace(b"\n", b"\r\n")))),
    (("a word in a marked page", "came out differently"), dict(tool=lambda d: swap(d / "pages/examples/ALL.md", b"All programs", b"The programs"))),
    (("a word outside the marks", "isn't the file that the marks"), dict(tool=lambda d: swap(d / "pages/docs/start/RUN.md", b"# 1. Run it", b"# 1. Run"))),
    (("a patch is missing", "doesn't name the same patches"), dict(tool=lambda d: (d / "owner/q5-things-to-copy.patch").unlink())),
    (("main moved in a page", "isn't the file that the marks"), dict(source=lambda d: swap(d / "docs/start/SHEET.md", b"work", b"Work"))),
    (("main moved under the series", "isn't the file that the patch was made for"), dict(source=lambda d: swap(d / "reference/lean/E3/README.md", b"Lean", b"LEAN"))))]
OUT.mkdir()
with ThreadPoolExecutor(4) as pool:
    rows = list(pool.map(lambda j: j(), JOBS))
for good, words in rows:
    print("ok   " if good else "WRONG", words)
print(f"{sum(g for g, _ in rows)} of {len(rows)} as they should be")
sys.exit(not all(g for g, _ in rows))
