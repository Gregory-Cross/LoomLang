import sys,json,signal,time,subprocess; S,part,parts=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.path[:0]=[S+'/w','/home/user/LoomLang/cloud-deliveries/2026-12-23-set-for-seven/tools']
import ev,writer
from collections import Counter
def al(*a): raise TimeoutError
signal.signal(signal.SIGALRM,al); C=Counter(); W=Counter(); shown=0
docs=json.load(open(S+'/w/e3docs.json'))[part::parts]
for lo in range(0,len(docs),60):
    chunk=[]
    for d,p in docs[lo:lo+60]:
        j=json.loads(d); j['context']['descriptors']['profile']='a4-pair'; chunk.append((json.dumps(j,ensure_ascii=False,separators=(',',':')),p))
    jobs=[]; mine=[]
    for d,p in chunk:
        for o in ('ordinary','linked-exact'):
            signal.setitimer(signal.ITIMER_REAL,3)
            try: r=writer.write(d,o)[:2]
            except writer.Silent as e: W[str(e)]+=1; r=None
            except TimeoutError: W['too long for this test '+json.loads(d)['start']]+=1; r=None
            except Exception as e: r=('crash '+repr(e),'')
            signal.setitimer(signal.ITIMER_REAL,0)
            if r: jobs.append((d,o)); mine.append((r,p))
    for (d,o),((a,b),p),(x,out,err) in zip(jobs,mine,ev.run(S+'/ref/evaluator',jobs,20,1)):
        ok=(str(a),b)==(x,out); C['equal' if ok else 'different',x]+=1
        if not ok and shown<5:
            shown+=1; A_,B_=b.split('\n'),out.split('\n'); i=next((i for i,(p_,q) in enumerate(zip(A_,B_)) if p_!=q),min(len(A_),len(B_))); u,v=(A_+['']*(i+1))[i],(B_+['']*(i+1))[i]; z=next((z for z,(g,h) in enumerate(zip(u,v)) if g!=h),min(len(u),len(v)))
            print('DIFF',json.loads(d)['start'],p,o,a,x,err[:150],'line',i,'\n  W',u[max(0,z-70):z+110],'\n  E',v[max(0,z-70):z+110])
print(dict(C),dict(W))
