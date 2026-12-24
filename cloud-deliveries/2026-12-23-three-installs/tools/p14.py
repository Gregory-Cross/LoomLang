import json,subprocess,sys,random,time
from concurrent.futures import ThreadPoolExecutor
S=sys.argv[1]; T=S+'/t/12'; random.seed(5)
def go(c):
    tag,n,k,r,big,name=c; ev=S+'/ev12/evaluator'
    ch=[[random.randrange(n) if n else 0, big if big else random.randrange(1000)] for _ in range(k)]; rd=[random.randrange(n) if n else 0 for _ in range(r)]
    t=[0]*max(n,1)
    for a,b in ch: t[a]=b
    f=f'{S}/p14-{name}.json'; json.dump(dict(data=[n,ch,rd],grant=dict(W=10**7,C=10**7)),open(f,'w'))
    p=subprocess.run([sys.executable,'-B',T+'/examples/run.py','14-changing-table','--input',f,'--evaluator',ev],capture_output=True,text=True)
    o=(p.stdout+p.stderr).strip().splitlines(); return tag, sum(t[a] for a in rd), p.returncode, [x[:150] for x in o if 'NOTE' not in x][-1:]
C=[(f'n={n} {k}+{k}',n,k,k,0,f'{n}-{k}') for n in (4,16,64,256,1024) for k in (100,130)]+[('n=1024 500+500',1024,500,500,0,'l5'),('n=1024 1000+1000',1024,1000,1000,0,'l10'),('n=4 500+500',4,500,500,0,'l4'),('n=256 256+256 (row)',256,256,256,0,'row'),('n=0',0,1,1,0,'z'),('n=0, no lists',0,0,0,0,'zz'),('n=1',1,1,1,0,'one'),('4096 digits',4,1,1,2**4096-1,'b'),('4097 digits',4,1,1,2**4096,'bb')]
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(go,C): print(*r)
