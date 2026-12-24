import re,subprocess,sys,shutil
from pathlib import Path
S=Path(sys.argv[1]); W=S/"reh"; shutil.rmtree(W,ignore_errors=True); W.mkdir()
subprocess.run(["git","clone","-q",sys.argv[2],str(W/"c")],check=True); c=W/"c"
subprocess.run(["git","-C",str(c),"checkout","-q","-B","main","9100b7f13a1c826e3015a754669834c2f6ff6947"],check=True)
for k,v in (("user.name","Claude"),("user.email","noreply@anthropic.com"),("core.autocrlf","true")): subprocess.run(["git","-C",str(c),"config",k,v],check=True)
D=Path(sys.argv[2]+"/cloud-deliveries/2026-12-24-last-form"); B=lambda p:re.findall(r"```powershell both\n(.*?)```",(D/p).read_text(),re.S)
I=B("INSTALL.md"); F=B("PAGE-FORM.md"); print(len(I),len(F))
s="$ErrorActionPreference='Continue'\n$PSNativeCommandArgumentPassing='Legacy'\nSet-Location '%s'\nif ((Get-Location).Path -ne '%s') { exit 9 }\n$WORK='%s'\n$PYTHON=@('python3')\n"%(c,c,W/"work")
s+=I[0]+F[0]+"".join(I[1:])+F[1]+"git rev-parse 'HEAD^{tree}'\ngit rev-list --count \"$BASE..HEAD\"\n"
(W/"all.ps1").write_text(s); 
r=subprocess.run([str(S/"pwsh/pwsh"),"-NoProfile","-File",str(W/"all.ps1")],capture_output=True,text=True); print(r.stdout[-6000:],r.stderr[-2000:],r.returncode)
