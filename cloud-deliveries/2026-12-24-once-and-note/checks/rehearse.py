"""Run the `both` blocks of INSTALL.md in a fresh clone with PowerShell, arguments as 5.1 hands them over. argv: scratch folder, repository with this branch, tree to install on, pwsh"""
import re, subprocess, sys
from pathlib import Path
S, R, T, PW = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]; W = S/"rehearsal"; W.mkdir(); c = W/"c"
subprocess.run(["git", "clone", "-q", T, str(c)], check=True); G = ["git", "-C", str(c)]; subprocess.run([*G, "checkout", "-q", "-B", "main"], check=True); subprocess.run([*G, "remote", "set-url", "origin", R], check=True)
for k, v in (("user.name", "Claude"), ("user.email", "noreply@anthropic.com"), ("core.autocrlf", "true")): subprocess.run([*G, "config", k, v], check=True)
blocks = re.findall(r"```powershell both\n(.*?)```", (Path(R)/"cloud-deliveries/2026-12-24-once-and-note/INSTALL.md").read_text(), re.S)
(W/"all.ps1").write_text("$PSNativeCommandArgumentPassing='Legacy'\nSet-Location '%s'\n$WORK='%s'\n$PYTHON=@('python3')\n" % (c, W/"work") + "".join(blocks) + "git revert --no-edit \"$BASE..HEAD\" | Out-Null\n\"after Back: [$(git diff --stat $BASE)]\"\n")
r = subprocess.run([PW, "-NoProfile", "-File", str(W/"all.ps1")], capture_output=True, text=True); print(len(blocks), "blocks"); print(r.stdout[-3000:], r.stderr[-1500:], r.returncode)
