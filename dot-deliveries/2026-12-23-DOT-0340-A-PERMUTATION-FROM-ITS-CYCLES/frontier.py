"""Frozen measured price frontier by explicit family, using exact tariff interpreter.
First >10M prefix is an over-budget witness, not a complete price. No monotonicity claim.
"""
import json,sys,signal,time,fcntl
from model import measure,render,unlist,YES
from transport import make_doc
from oracle import short_word,accept
GRID=list(range(1,41))+[48,56,64,80,96,128,160,192,256,320,384,512,768,1024]
def parts(f,n):
    if f=='single':return [n]
    if f=='ones':return [1]*n
    if f=='twos':return [1]*(n%2)+[2]*(n//2)
    if f=='staircase':
        a=[];remain=n;k=1
        while remain:
            x=min(k,remain);a.append(x);remain-=x;k=k%5+1
        return sorted(a)
    raise ValueError(f)
def on_alarm(sig,frame):raise TimeoutError
signal.signal(signal.SIGALRM,on_alarm)
# Acquire desk lock per bounded price-model job, release promptly. Limit each calculation to 20s.
lock=sys.argv[2];out=open(sys.argv[1],'w',encoding='utf8')
def run(arm,f,n):
    p=parts(f,n);key=f'{f}-{n}';w=short_word(p)
    start=time.monotonic();v=None
    with open(lock,'r+b') as l:
      fcntl.flock(l,fcntl.LOCK_EX)
      try:
        signal.alarm(20)
        v,m=measure(make_doc(arm,p if arm=='constructor' else [p,w],key),limit=10_000_000)
        if m['outcome']=='return':assert (unlist(v)==w if arm=='constructor' else v==YES)
      except TimeoutError:m={'outcome':'NOT RUN-model-time-cap','W':None,'C':None,'events':None}
      except (MemoryError,RecursionError) as ex:m={'outcome':'NOT RUN-model-'+type(ex).__name__,'W':None,'C':None,'events':None}
      finally:signal.alarm(0);fcntl.flock(l,fcntl.LOCK_UN)
    row={'arm':arm,'family':f,'n':n,'parts_count':len(p),'elapsed_s':round(time.monotonic()-start,6),**m};print(json.dumps(row,separators=(',',':')),file=out,flush=True)
    return row
# Interleave arms/families by running their complete predetermined schedule; no data-dependent model choice.
for arm in ['constructor','checker']:
 for f in ['single','ones','twos','staircase']:
    lo=0;hi=None
    for n in GRID:
        r=run(arm,f,n)
        if r['outcome']=='return':lo=n
        elif r['outcome']=='over-work-limit':hi=n;break
        else:break
    if hi is not None:
        while hi-lo>1:
            n=(lo+hi)//2;r=run(arm,f,n)
            if r['outcome']=='return':lo=n
            elif r['outcome']=='over-work-limit':hi=n
            else:break
    print(json.dumps({'arm':arm,'family':f,'summary':True,'largest_measured_fit':lo,'first_bracket_over':hi,'global_max_claim':False}),file=out,flush=True)
    print(arm,f,lo,hi,flush=True)
out.close()
