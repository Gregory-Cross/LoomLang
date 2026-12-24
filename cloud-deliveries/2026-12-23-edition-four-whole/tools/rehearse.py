"""Runs the blocks marked `both` of INSTALL.md, and the lines of the choice, in PowerShell 7 with arguments handed over as 5.1 does. usage: rehearse.py PWSH INSTALL.md CLONE WORK CHOICE...   (LastStep names)"""
import re, subprocess, sys
from pathlib import Path
pw, page, clone, work, choice = sys.argv[1], Path(sys.argv[2]).read_text(encoding="utf-8"), sys.argv[3], sys.argv[4], sys.argv[5:]
blocks = re.findall(r"```powershell both\n(.*?)```", page, re.S); last = [m for m in re.findall(r"`(LastStep '([\w.-]+)' '[^']*')`", page)]; msg = {n: l for l, n in last}
script = ["$PSNativeCommandArgumentPassing = 'Legacy'", f"$WORK = '{work}'", "$PYTHON = , 'python3'", f"Set-Location '{clone}'"]
for b in blocks:
    if b.startswith("git diff --stat $BASE"): script += [msg.get(c, "LastStep '%s' 'x'" % c) for c in choice]
    script.append(b)
p = Path(work + ".ps1"); p.write_text("\n".join(script), encoding="utf-8"); r = subprocess.run([pw, "-NoProfile", "-File", str(p)], capture_output=True, text=True); print(r.stdout); print("ERRORS:", r.stderr[-1500:])
