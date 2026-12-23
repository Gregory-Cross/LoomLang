"""Which tracked files bind the sha256 (or git blob id) of an evaluator page, and by which line."""
import hashlib,subprocess,sys,json
from pathlib import Path
R=Path("/home/user/LoomLang"); E=R/"docs/spec/evaluator"
pages=sys.argv[1:]
files=subprocess.run(["git","-C",str(R),"ls-files","-z"],capture_output=True,text=True).stdout.split("\0")
keys={}
for p in pages:
    b=(E/p).read_bytes(); keys[p]=(hashlib.sha256(b).hexdigest().encode(),)
for f in files:
    if not f: continue
    q=R/f
    if not q.is_file(): continue
    t=q.read_bytes()
    for p,(h,) in keys.items():
        n=t.lower().count(h)
        if n:
            i=t.lower().find(h); print(p,"<-",f,"line",t[:i].count(b"\n")+1,"x%d"%n)
