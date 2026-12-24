"""rehearse.py PAGE OUT.ps1 W ADDRESS [SKIP...]: all PowerShell blocks of the numbered steps of a page in order, each line shown before its answer. Changed for Linux:
the folder $W, backslashes, evaluator images stay evaluator.exe, and the two questions, whose answers are given here."""
import re, sys
page, out, W, mail = sys.argv[1:5]; text = open(page, encoding="utf-8").read().split("## When a step fails")[0]
o = ["$PSNativeCommandArgumentPassing = 'Legacy'", "$ErrorActionPreference = 'Continue'"]
for part in re.split(r"(?m)^(?=## )", text):
    for b in re.findall(r"^```powershell\n(.*?)^```", part, re.S | re.M):
        if "git pull --ff-only" in b: b = "Set-Location \"$env:LOOM_SCRATCH/team\"\n" + b
        b = b.replace("'\\| MATCH$'", "@BAR@"); b = b.replace("'[\\w.+-]+@[\\w-]+\\.[\\w.-]+'", "@MAIL@"); b = b.replace("\\", "/").replace("@BAR@", "'\\| MATCH$'").replace("@MAIL@", "'[\\w.+-]+@[\\w-]+\\.[\\w.-]+'")
        b = re.sub(r"(?m)^\$W = '[^']*'", "$W = '%s'" % W, b); b = b.replace("Read-Host 'Name for the commits'", "'Claude A (Coordinator)'").replace("Read-Host 'Address for the commits'", "'%s'" % mail)
        if "function Put" in b: o.append(b); continue
        for l in b.splitlines():
            if l.strip(): o += ["Write-Output ('>>> ' + '%s' + '   [' + (Get-Date -Format HH:mm:ss) + ']')" % re.sub(r"\s{2,}# .*", "", l).replace("'", "''"), l]
open(out, "w", encoding="utf-8").write("\n".join(o) + "\n")
