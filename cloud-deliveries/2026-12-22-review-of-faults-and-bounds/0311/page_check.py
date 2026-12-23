#!/usr/bin/env python3
"""Runs every sh block of a page in order in one shell, in a new folder with its own HOME, and checks that each line
of its text blocks was printed. Usage: page_check.py PAGE NEW_FOLDER [PATH]. Lines with sudo are skipped and named.
The page's one edit by hand ("W":2 to "W":1 in hello-edit.json) is made after the cp."""
import os, pathlib, re, subprocess, sys, time
page = pathlib.Path(sys.argv[1]).read_text(); new = pathlib.Path(sys.argv[2]).resolve(); (new/"home").mkdir(parents=True)
cmds = []
for b in re.findall(r"```sh\n(.*?)```", page, re.S):
    for c in b.strip().splitlines():
        if c.startswith("sudo"): print("SKIPPED", c); continue
        cmds.append(c)
        if c.startswith("cp "): cmds.append("""sed -i 's/"W":2/"W":1/' hello-edit.json""")
script = "".join(f"{c}\necho \"##EXIT $? $(date +%s.%N)\"\n" for c in cmds)
env = {**os.environ, "HOME": str(new/"home")}
if len(sys.argv) > 3: env["PATH"] = sys.argv[3]
t = time.time()
out = subprocess.run(["bash"], input=script, cwd=new, env=env, capture_output=True, text=True, timeout=600)
text = out.stdout; exits = re.findall(r"##EXIT (\d+) ([\d.]+)", text); bad = 0
for c, (e, at) in zip(cmds, exits):
    bad += e != "0"; print(f"exit {e} {float(at)-t:6.1f} s  {c[:110]}"); t = float(at)
want = [l for b in re.findall(r"```text\n(.*?)```", page, re.S) for l in b.strip().splitlines()]
for l in want:
    if l not in text.splitlines(): bad += 1; print("NOT PRINTED:", l)
print(f"{len(cmds)} commands, {len(want)} shown lines, {bad} faults"); 
if bad: print(out.stderr[-600:].replace(str(new), "NEW"))
sys.exit(bool(bad))
