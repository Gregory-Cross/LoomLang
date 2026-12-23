"""offsets.py CLONE PATCH..: applies the parts in order in CLONE (at the base commit) and says for each hunk that lands on another line how often its old text occurs in the file"""
import re,subprocess,sys
from pathlib import Path
T=Path(sys.argv[1]); hunks=moved=0
for p in sys.argv[2:]:
    f=None; h=[]; at={}
    for l in Path(p).read_bytes().decode().split("\n"):
        if l.startswith("--- "): f=None
        elif l.startswith("+++ "): f=l[4:].split("\t")[0].removeprefix("b/")
        elif l.startswith("@@"): h.append([f,int(re.match(r"@@ -(\d+)",l)[1]),[]])
        elif h and f and l[:1] in(" ","-"): h[-1][2].append(l[1:])
        elif l.startswith("diff "): f=None
    for f,line,old in h:
        hunks+=1
    pre={f:(T/f).read_bytes().decode() for f,_,_ in h if (T/f).exists()}
    q=subprocess.run(["git","apply","--index","-v",p],cwd=T,capture_output=True,text=True)
    if q.returncode: sys.exit(p+q.stderr[-300:])
    f=None; per={}
    for x in h: per.setdefault(x[0],[]).append(x)
    for l in q.stderr.splitlines():
        if l.startswith("Checking patch "): f=l[15:-3]
        m=re.match(r"Hunk #(\d+) succeeded at \d+ \(offset (-?\d+) lines?\)",l)
        if m:
            old="\n".join(per[f][int(m[1])-1][2]); n=pre[f].count(old); moved+=1; print(Path(p).name,f,"hunk",m[1],"offset",m[2],"| its old text occurs",n,"time" if n==1 else "times")
print(hunks,"hunks,",moved,"with an offset")
