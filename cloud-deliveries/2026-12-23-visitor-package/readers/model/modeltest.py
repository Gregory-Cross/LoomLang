"""Hidden inputs for the three programs that a fresh model wrote from docs/start/MODEL.md alone. usage: modeltest.py EVALUATOR FOLDER"""
import json,subprocess,sys
ev,folder=sys.argv[1:]
def run(doc,v):
    pool=dict(doc['pool'])
    def dec(k):
        x=pool[k]
        return x if type(x) is int else tuple(map(dec,x[1])) if x[0]=='tuple' else ('case',*x[1:4],dec(x[4]))
    used=set()
    def lits(o):
        if isinstance(o,list):
            if len(o)==2 and o[0]=='literal': used.add(o[1])
            for y in o: lits(y)
        elif isinstance(o,dict):
            for y in o.values(): lits(y)
    lits(doc['program'])
    def keep(k):
        x=doc['pool'][k]; out={k}
        if type(x) is list:
            for y in (x[1] if x[0]=='tuple' else [x[4]]): out|=keep(y)
        return out
    names=set().union(*map(keep,used)) if used else set()
    pool={k:doc['pool'][k] for k in names}; by={dec(k):k for k in pool}
    def put(v):
        if v in by: return by[v]
        node=v if type(v) is int else ['tuple',[put(a) for a in v]]
        k='in%d'%len(pool); pool[k]=node; by[v]=k; return k
    d=dict(doc,pool=pool); d['admissions']={'input':put(v)}
    d['pool']=pool; b=json.dumps(d).encode()
    p=subprocess.run([ev,d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=30)
    if p.returncode: return p.stderr.decode()
    rows=[json.loads(x) for x in p.stdout.splitlines()]; end=rows[-1].get('projection',rows[-1]); return end.get('result',end)
def show(v): return str(v) if type(v) is int else '⟨'+','.join(map(show,v))+'⟩'
def total(v): return v if type(v) is int else sum(map(total,v))
T={'t1':(lambda v:v[0]*v[1],[(13,11),(0,0),(0,9),(9,0),(1,1),(7,2**40),(123456789,987654321),(5,2**39+1)]),
 't2':(lambda v:(len(v),max(v,default=0)),[(4,9,2),(),(0,),(7,7),(1,2,3,4,5),(9,1,1),(0,0,3)]),
 't3':(total,[(1,(2,()),((3,),)),0,5,(),((),()),((((4,),),),4),(1,2,3),((1,1),(1,(1,1)))])}
bad=0
for t,(f,xs) in T.items():
    doc=json.load(open(f'{folder}/{t}.json')); r=[(x,run(doc,x),show(f(x))) for x in xs]; w=[a for a in r if str(a[1])!=a[2]]; bad+=len(w); print(t,len(r)-len(w),'of',len(r),'right',w[:3])
sys.exit(bad>0)
