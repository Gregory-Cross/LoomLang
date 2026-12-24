"""rehearse_ps.py PAGE REPO WORK PWSH : runs the `both` blocks of the page in a fresh clone with PowerShell on Linux, then "Back"; parses the `pc` blocks; and shows how each word of a `pc`
command reaches Python (a stand-in prints its arguments), since quoting is where PowerShell 5.1 goes wrong."""
import os,re,subprocess,sys
from pathlib import Path
page,repo,work,ps=sys.argv[1:]; work=Path(work); work.mkdir(); t=Path(page).read_text(encoding="utf-8"); clone=work/"repo"
g=lambda *a:subprocess.run(["git",*a],check=True,capture_output=True); g("clone","-q",repo,str(clone)); g("-C",str(clone),"checkout","-q","-B","main",os.environ.get("START","841eb91f")); g("-C",str(clone),"config","user.name","Claude"); g("-C",str(clone),"config","user.email","noreply@anthropic.com")
blocks=re.findall(r"^```powershell (both|pc)\n(.*?)^```$",t,re.M|re.S); print(len(blocks),"blocks")
env=dict(os.environ,DOTNET_SYSTEM_GLOBALIZATION_INVARIANT="1",PYTHONDONTWRITEBYTECODE="1",NO_COLOR="1",TERM="dumb"); head="$PSNativeCommandArgumentPassing='Legacy'; $WORK='%s'; $PYTHON='%s'\n"
def run(name,text,python,w,show=True):
    f=work/(name+".ps1"); f.write_text(head%(w,python)+text,encoding="utf-8"); q=subprocess.run([ps,"-NoProfile","-File",str(f)],cwd=clone,env=env,capture_output=True,text=True); print("==",name,"exit",q.returncode); print(q.stdout[-7000:] if show else "",q.stderr[-1500:]); return q.stdout
both="".join(b for k,b in blocks if k=="both")
back="\ngit revert --no-edit \"$BASE..HEAD\" | Out-Null; $LASTEXITCODE\ngit diff --stat $BASE\n'end of Back'\n"
out=run("both",both+back,"python3",work/"w"); print("committed",out.count("committed "),"STOP" in out)
parse="$n=0; foreach($f in Get-ChildItem '%s/pc-*.txt'){ $e=$null; [void][System.Management.Automation.Language.Parser]::ParseFile($f.FullName,[ref]$null,[ref]$e); $n+=$e.Count; $e }; \"faults of the parser: $n\"\n"%work
for i,(k,b) in enumerate(blocks): (work/f"pc-{i}.txt").write_text(b,encoding="utf-8")
run("parse",parse,"python3",work/"w")
echo=work/"echo.py"; echo.write_text("#!/usr/bin/env python3\nimport sys\nif '-c' in sys.argv: print('baseline b2')\nelse: print('   ARGS',sys.argv[1:])\n"); echo.chmod(0o755)
pc="".join(b for k,b in blocks if k=="pc"); pc=re.sub(r"^(git|New-Item).*$","",pc,flags=re.M).replace("cmd /c","'cmd /c' +")
setup=both[:both.index("Py --version")]+"$P='P'; $BASE='B'\n"+both[both.index("$D = "):both.index("$GATE")]
run("no python",both.replace("py.exe","none.exe"),"none",work/"w3") if g("-C",str(clone),"checkout","-q","-B","main",os.environ.get("START","841eb91f")) else None
run("echo",setup+pc,str(echo),work/"w2")
