"""rehearse.py PAGE OUT.ps1 ROOT [FROM [TO [FILTER]]] : the PowerShell blocks of a page, from the heading that begins with FROM to the one that begins with TO, as a script that types them line by line.
A line that ends in an error doesn't stop the next one, as in a console. Before each answer stands the line, with what the page expects. Nothing is changed but: `$ROOT` is set
before the first block, the two questions of B are answered, and the address of the repository leads to a copy by Git's own insteadOf. FILTER both: only blocks marked so."""
import re, sys
page, out, root, *rest = sys.argv[1:]; frm, to, only = (rest + ["", "", ""])[:3]
text = open(page, encoding="utf-8", newline="").read(); parts = re.split(r"(?m)^(?=## )", text)[1:]
heads = [p.split("\n")[0][3:] for p in parts]; i = next(k for k, h in enumerate(heads) if h.startswith(frm)) if frm else 0; j = next((k for k, h in enumerate(heads) if to and h.startswith(to)), len(parts))
q = lambda s: "'" + s.replace("'", "''") + "'"
o = ["$PSNativeCommandArgumentPassing = 'Legacy'", "$ErrorActionPreference = 'Continue'", "$ROOT = " + q(root)]
def statements(b):
    keep = []
    for l in b.split("\n"):
        keep.append(l)
        if sum(x.count("{") - x.count("}") for x in (re.sub(r"\s{2,}# .*", "", y) for y in keep)) == 0:
            if "".join(keep).strip(): yield "\n".join(keep)
            keep = []
    assert not "".join(keep).strip(), keep
window = next(k for k, h in enumerate(heads) if h.startswith("The window"))
for k in ([window] if i > window else []) + list(range(i, j)):
    o.append("Write-Output " + q("\n#### " + heads[k]))
    for mark, b in re.findall(r"^```powershell (\w+)\n(.*?)^```", parts[k], re.S | re.M):
        if only and mark not in (only, "ask"): continue
        for s in statements(b):
            s = s.replace("Read-Host 'Name for the commits'", "'Claude A (Coordinator)'").replace("Read-Host 'Address for the commits'", "'claude-a@loom.invalid'")
            if k != window: o.append("Write-Output (" + q(">>> " + s) + " + '   [' + (Get-Date -Format HH:mm:ss) + ']')")
            o.append("try { . ([scriptblock]::Create(" + q(s) + ")) } catch { \"THROWN: $_\" }")
open(out, "w", encoding="utf-8").write("\n".join(o) + "\n")
