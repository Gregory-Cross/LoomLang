import sys,subprocess,os,time
from pathlib import Path
S=Path(os.environ["S"]); L=Path(os.environ["L"]); d,top=sys.argv[1:3]
lean=str(S/"tool/lean-4.34.0-linux/bin/lean"); t=S/f"t/{d}.text"; j=S/f"t/J{d}.lean"
src=(S/"j/E3/checks/Judge.lean").read_text().replace("  let own (n : Name) :=","  let mut a := 0\n  let mut b := 0\n  for (n, _) in s.env.constants.toList do if library.contains n then a := a + 1 else b := b + 1\n  IO.println s!\"library {a} own {b}\"\n  let own (n : Name) :=",1)
j.write_text(src)
with open(t,"wb") as f: subprocess.run(["lake","env",lean,"-s65536","--run",str(L/"E3/checks/Export.lean"),*sys.argv[2:]],cwd=L/d,stdout=f,check=True)
a=time.time(); p=subprocess.run([lean,"-s65536",str(j)],env={**os.environ,"JUDGE_TEXT":str(t),"JUDGE_OUT":str(S/f"t/{d}.out")},capture_output=True,text=True); print(d,p.stdout[-300:],t.stat().st_size//2**20,"MB",f"{time.time()-a:.0f} s, files",open(t,"rb").read().count(b"\nF ")+1)
