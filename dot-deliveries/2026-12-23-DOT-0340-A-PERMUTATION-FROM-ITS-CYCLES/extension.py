"""Second frozen extension only for arms/families whose first model grid fits through n=1024."""
import sys,json,signal,time,fcntl
from pathlib import Path
from iter_model import measure_iter
from model import render,YES,unlist
from transport import make_doc
from oracle import short_word
# Avoid importing frontier.py, which is an executable driver, not a library.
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

def agreement(modelpath,panelpath):
    p=json.loads(Path(panelpath).read_text());rows={(x['id'],x['arm']):x for x in map(json.loads,Path(modelpath).read_text().splitlines())};n=0
    for g in p['good']:
        for arm,root in [('constructor',g['parts']),('checker',[g['parts'],g['word']])]:
            v,m=measure_iter(make_doc(arm,root,g['id']));e=rows[g['id'],arm];assert render(v)==e['rendered'] and all(m[k]==e[k] for k in m),(arm,g,m,e);n+=1
    for g in p['bad']:
        v,m=measure_iter(make_doc('checker',g['root'],g['id']));e=rows[g['id'],'checker'];assert render(v)==e['rendered'] and all(m[k]==e[k] for k in m);n+=1
    print('iterative/recursive model exact comparison',n,flush=True);assert n==1124

def run(arm,f,n,lock,out):
    p=parts(f,n);key=f'{f}-{n}';w=short_word(p)
    start=time.monotonic()
    with open(lock,'r+b') as l:
      fcntl.flock(l,fcntl.LOCK_EX)
      try:
        signal.alarm(20)
        v,m=measure_iter(make_doc(arm,p if arm=='constructor' else [p,w],key),limit=10_000_000)
        if m['outcome']=='return':assert (unlist(v)==w if arm=='constructor' else v==YES)
      except TimeoutError:m={'outcome':'NOT RUN-model-time-cap','W':None,'C':None,'events':None}
      except (MemoryError,RecursionError) as ex:m={'outcome':'NOT RUN-model-'+type(ex).__name__,'W':None,'C':None,'events':None}
      finally:signal.alarm(0);fcntl.flock(l,fcntl.LOCK_UN)
    row={'arm':arm,'family':f,'n':n,'parts_count':len(p),'elapsed_s':round(time.monotonic()-start,6),**m};print(json.dumps(row,separators=(',',':')),file=out,flush=True)
    return row
if __name__=='__main__':
    signal.signal(signal.SIGALRM,lambda *args:(_ for _ in ()).throw(TimeoutError()))
    mode=sys.argv[1]
    if mode=='agree':agreement(sys.argv[2],sys.argv[3]);raise SystemExit
    assert mode=='extend'
    initial,outpath,lock=sys.argv[2:];rows=[json.loads(x) for x in Path(initial).read_text().splitlines()]
    eligible=[(x['arm'],x['family']) for x in rows if x.get('summary') and x['largest_measured_fit']==1024 and x['first_bracket_over'] is None]
    with open(outpath,'w') as out:
      for arm,f in eligible:
        lo=1024;hi=None
        for n in [1536,2048,3072,4096,6144,8192,12288,16384,24576,32768]:
            row=run(arm,f,n,lock,out)
            if row['outcome']=='return':lo=n
            elif row['outcome']=='over-work-limit':hi=n;break
            else:break
        if hi is not None:
            while hi-lo>1:
                n=(lo+hi)//2;row=run(arm,f,n,lock,out)
                if row['outcome']=='return':lo=n
                elif row['outcome']=='over-work-limit':hi=n
                else:break
        print(json.dumps({'arm':arm,'family':f,'summary':True,'largest_measured_fit':lo,'first_bracket_over':hi,'global_max_claim':False}),file=out,flush=True)
        print('extension',arm,f,lo,hi,flush=True)
