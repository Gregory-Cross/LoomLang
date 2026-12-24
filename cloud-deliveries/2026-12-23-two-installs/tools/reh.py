"""reh.py PAGE OUT.ps1 W EVALUATOR: the PowerShell lines of a page in order, each shown before its answer; / for \\ and the paths of this machine."""
import re,sys
page,out,W,E=sys.argv[1:]; S="SCRATCH"; L=[]
for b in re.findall(r"^```powershell\n(.*?)^```",open(page,encoding="utf-8").read(),re.S|re.M): L+=[l for l in b.splitlines() if l.strip()]
o=["$PSNativeCommandArgumentPassing = 'Legacy'","$env:PATH = '%s/w/bin:' + $env:PATH"%S,"$env:LOOM_OCAML_TOOLCHAIN = '%s/gt'"%S]
for l in L:
    l=l.replace("'\\| MATCH$'","@BAR@").replace("\\","/").replace("@BAR@","'\\| MATCH$'"); l=re.sub(r"^\$W = '[^']*'","$W = '%s'"%W,l); l=re.sub(r"^\$E = 'C:[^']*'","$E = '%s'"%E,l)
    o+=["Write-Output '>>> %s'"%re.sub(r"\s+# .*","",l).replace("'","''"),l]
open(out,"w",encoding="utf-8").write("\n".join(o)+"\n")
