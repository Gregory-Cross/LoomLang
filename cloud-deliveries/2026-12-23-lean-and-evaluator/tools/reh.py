"""reh.py PAGE OUT.ps1 KIND W : the page's PowerShell lines, in order, each shown before its answer; / for \\ and paths of this machine."""
import re, sys
page, out, kind, W = sys.argv[1:]; t = open(page, encoding="utf-8").read(); lines = []
for lang, body in re.findall(r"^```(powershell(?:-four)?)\n(.*?)^```", t, re.S | re.M):
    if lang.endswith("four") and kind != "four": continue
    lines += [l for l in body.splitlines() if l.strip()]
S = "SCRATCH"
o = ["$PSNativeCommandArgumentPassing = 'Legacy'", "function py { python3 %s/w/py.py @args }" % S, "$env:LOOM_OCAML_TOOLCHAIN = '%s/gt'" % S]
for l in lines:
    if l.startswith("$W = "): l = "$W = '%s'; $K = '%s'" % (W, kind)
    l = l.replace("\\", "/").replace(".Replace('/', '/')", "").replace("git fetch -q origin claude/cloud", "git fetch -q pkg claude/cloud")
    if l.startswith("if ($K") and False: continue
    show = re.sub(r"\s+# .*", "", l).replace("'", "''")
    o += ["Write-Output '>>> %s'" % show, l]
open(out, "w", encoding="utf-8").write("\n".join(o) + "\n")
