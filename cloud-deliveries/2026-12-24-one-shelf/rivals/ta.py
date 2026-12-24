import json,sys
from loomkit import start,run
from a import pi
EV="./loom-linux/evaluator"
doc=json.load(open(sys.argv[1])); bad=n=0
for a in sys.argv[2:]:
    r=range(int(a.split("-")[0]),int(a.split("-")[1])+1) if "-" in a else [int(a)]
    for N in r:
        g=run(EV,start(doc,N,"a3b-pair")); ok=str(g["answer"])==str(pi(N)); n+=1; bad+=not ok
        if not ok or "-" not in a: print(N,"ok" if ok else f"BAD want {pi(N)}",g,flush=True)
        if bad>4: sys.exit("stop")
print("runs",n,"bad",bad)
