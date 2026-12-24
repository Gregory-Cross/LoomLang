"""rehearse.py PWSH INSTALL.md CLONE WORK : runs the blocks marked `both` of the page, from the page, in PowerShell 7 with arguments handed over as 5.1 does. CLONE stands at the base, its origin has the branch of the page."""
import re, subprocess, sys, time
from pathlib import Path
pw, page, clone, work = sys.argv[1], Path(sys.argv[2]).read_text(encoding="utf-8"), sys.argv[3], sys.argv[4]
blocks = re.findall(r"```powershell both\n(.*?)```", page, re.S)
p = Path(work + ".ps1"); p.write_text("\n".join(["$PSNativeCommandArgumentPassing = 'Legacy'", f"$WORK = '{work}'", "$PYTHON = , 'python3'", f"Set-Location '{clone}'", *blocks]), encoding="utf-8")
t = time.time(); r = subprocess.run([pw, "-NoProfile", "-File", str(p)], capture_output=True, text=True); print(r.stdout); print("ERRORS:", r.stderr[-1500:]); print(len(blocks), "blocks,", round(time.time() - t), "s")
