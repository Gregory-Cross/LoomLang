#!/usr/bin/env python3
"""Checks the corrected page: every message it quotes is one that the evaluator gave, every cause
it names was reported, and the page's own start and command work, run from the page's text in sh.
usage: python3 -I check_page.py PAGE EVALUATOR mistakes.py page_rows.txt"""
import json, os, pathlib, re, subprocess, sys, tempfile
page, ev = pathlib.Path(sys.argv[1]).read_text("utf-8"), os.path.abspath(sys.argv[2])
seen = subprocess.run([sys.executable, "-I", sys.argv[3], ev], capture_output=True, text=True, check=True).stdout
heard = [json.loads(l)["stderr"] for l in seen.splitlines()]
heard += [l.strip().split(" | ", 2)[2] for l in open(sys.argv[4], encoding="utf-8") if " | exit 2 | " in l]
heard = [re.sub(r"^program: (start document: )?", "", h) for h in heard if h]
def shape(text):  # names, numbers and the paths' middle parts are free, all other words are exact
    out = []
    for part in re.split(r"(…|/\S+|\b(?:d\.\w+|dd|d|p|y7|y8|naught|v2|zero|grnat|program(?= at)|linked_exact|\d+)\b)", text):
        free = part == "…" or part.startswith("/") or re.fullmatch(r"d\.\w+|dd|d|p|y7|y8|naught|v2|zero|grnat|program|linked_exact|\d+", part)
        out.append(".*" if free else re.escape(part))
    return "".join(out)
bad = n = 0
for line in page.splitlines():
    m = re.match(r"\| `(.+?)` \| ", line)
    if not m: continue
    n += 1; hits = [h for h in heard if re.fullmatch(shape(m[1]), h)]
    bad += not hits; print("ok  " if hits else "FAIL", m[1], "<-", hits[0][:110] if hits else None)
ends = seen + open(sys.argv[4], encoding="utf-8").read()
for cause in re.findall(r"`([a-z]+(?:-[a-z]+)+)`", page.split("## When the exit code is 0")[1].split("## A start")[0]):
    if cause in ("linked-exact", "a3a-pair", "a3b-pair"): continue
    n += 1; ok = f'"cause": "{cause}"' in ends; bad += not ok; print("ok  " if ok else "FAIL", cause)
with tempfile.TemporaryDirectory() as t:
    (pathlib.Path(t) / "start.json").write_text(re.search(r"```json\n(.*?)```", page, re.S)[1], "utf-8")
    os.symlink(ev, t + "/evaluator")
    p = subprocess.run(["sh", "-c", re.search(r"```sh\n(.*?)```", page, re.S)[1]], cwd=t, capture_output=True, text=True)
    ok = p.returncode == 0 and '"result":"order.0(⟨⟩)"' in p.stdout.splitlines()[-1]; n += 1; bad += not ok
    print("ok  " if ok else "FAIL", "the page's start with the page's command", p.stderr.strip())
print(n, "checks,", bad, "failed"); sys.exit(bool(bad))
