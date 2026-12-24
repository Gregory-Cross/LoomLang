import sys, json
from loomkit import start, run
import rivals, jobs12
ev=sys.argv[1]; NS=[int(x) for x in sys.argv[2].split(",")]
for job in rivals.R3:
    for ed,R,prof in ((3,rivals.R3,"a3b-pair"),(4,rivals.R4,"a4-pair")):
        for name,prog,f in R[job]:
            out=[]
            for n in NS:
                d=jobs12.data(job,n); g=run(ev,start(prog,jobs12.form(job,f,d),prof)); ok=str(g["answer"])==jobs12.show(jobs12.reader(job,name)(d))
                out.append(f"{g.get('work')}/{g.get('construction')} {g.get('lines')}l"+("" if ok else " WRONG"))
            print(f"{job:9}E{ed} {f:13}{name[:40]:41}"," | ".join(out),flush=True)
