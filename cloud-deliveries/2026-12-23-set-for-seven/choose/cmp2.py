import sys,json; S=sys.argv[1]; sys.path[:0]=[S+'/w','/home/user/LoomLang/cloud-deliveries/2026-12-23-set-for-seven/tools']
import ev,writer
from collections import Counter
pool=[json.loads(l) for l in open(S+'/w/all.jsonl')]; pool=[p for p in pool if p[0] in ('MINE','OCF','CF')]
jobs=[(d,o) for _,d in pool for o in ('ordinary','linked-exact')]; E=ev.run(S+'/ref/evaluator',jobs,10,4); C=Counter(); n=0; big=0
for (d,o),(x,out,err) in zip(jobs,E):
    try: a,b,_=writer.write(d,o)
    except writer.Silent as e: C['silent '+str(e)]+=1; continue
    ok=(str(a),b)==(x,out); C[ok,x]+=1; big=max(big,len(out))
    if not ok and n<12:
        n+=1; A,B=b.split('\n'),out.split('\n'); i=next((i for i,(p,q) in enumerate(zip(A,B)) if p!=q),min(len(A),len(B))); p,q=(A+['']*(i+1))[i],(B+['']*(i+1))[i]; k=next((k for k,(u,v) in enumerate(zip(p,q)) if u!=v),min(len(p),len(q)))
        print('DIFF',json.loads(d)['start'],o,'exit',a,x,err[:160],'line',i,'\n  W',p[max(0,k-70):k+120],'\n  E',q[max(0,k-70):k+120])
print(C,big)
