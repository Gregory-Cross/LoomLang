"""fuzz.py SHELF EVALUATOR SEED N [plant] : EVALUATOR may be loom.js, the second evaluator of main, which writes no record and is quicker; random true and spoilt questions/certificates for programs 08-13. Whenever the
shelf would say SHOWN, the claim must be true by the brute-force oracle of truth.py. plant: the oracle is falsified, so faults must appear."""
import sys,json,random,copy,os,collections;from pathlib import Path;from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode=True;sys.path[:0]=[str(Path(__file__).parent),str(Path(__file__).parent.parent/'sheet'),os.path.abspath(sys.argv[1])]
import run as shelf;from truth import *;from loomrun import run
ev,R,N=os.path.abspath(sys.argv[2]),random.Random(int(sys.argv[3])),int(sys.argv[4]);plant=len(sys.argv)>5
import importlib
def spoil(x):
    """change one leaf number, or drop / repeat / swap an element of a list"""
    x=copy.deepcopy(x);spots=[]
    def walk(v):
        for k in (range(len(v)) if type(v) is list else list(v)):
            spots.append((v,k))
            if type(v[k]) in (list,dict): walk(v[k])
    walk(x)
    for _ in range(R.choice((1,1,2))):
        v,k=R.choice(spots)
        if type(v) is list and k<len(v) and R.random()<.3:
            r=R.random()
            if r<.4: del v[k]
            elif r<.7: v.insert(k,copy.deepcopy(v[k]))
            else: j=R.randrange(len(v));v[j],v[k]=v[k],v[j]
        elif (type(v) is dict or k<len(v)) and type(v[k]) is int: v[k]+=R.choice((-2,-1,1,1,2))
    return x
def make(kind):
    if kind=='prime':
        n=R.choice([2,3,5,7,11,13,17]);q={'n':n,'claim':'prime'};e={'proof':pratt(n)}
        if R.random()<.5: q['n']=R.choice([4,6,8,9,15])
        return q,e
    if kind=='shortest':
        n=R.randrange(1,5);E=[[R.randrange(1,n+1),R.randrange(1,n+1),R.randrange(-2,5)] for _ in range(R.randrange(0,6))];s,t=R.randrange(1,n+1),R.randrange(1,n+1)
        d=dist(n,s,t,E);return {'n':n,'s':s,'t':t,'edges':E,'claim':'distance','distance':int(d) if d not in(None,-INF) else R.randrange(-2,4)},walk_cert(n,s,t,E)
    if kind=='pell':
        d=R.choice([2,3,5,6,7,8,10,11,12]);a,p,x,y=pell_cf(d)
        if R.random()<.4: x,y=x*x+d*y*y,2*x*y
        return {'d':d,'claim':'plus','x':x,'y':y},{'a0':a,'period':p}
    if kind=='planarity':
        n=R.randrange(1,6);al=[[i,j] for i in range(n) for j in range(i+1,n)];E=al if R.random()<.2 else R.sample(al,R.randrange(len(al)+1))[:5]
        rot=[[x for x in range(2*len(E)) if E[x//2][x%2]==v] for v in range(n)]
        for r in rot: R.shuffle(r)
        return {'n':n,'edges':E,'claim':'planar'},planar_cert(n,E,rot)
    if kind=='polynomial':
        if R.random()<.6:
            p=R.choice([2,3,4,5,6,9]);f=[p*R.randrange(-3,4) for _ in range(R.randrange(1,4))]+[1];return {'coefficients':f,'claim':'eisenstein'},{'prime':p,'shift':R.choice((0,0,0,1))}
        fs=[[R.randrange(2),1] if R.random()<.5 else [1,1,1] for _ in range(R.randrange(1,3))];f=[1]
        for a in fs: f=pmul(f,a)
        f=[c%2+R.choice((0,0,2,-2)) if i<len(f)-1 else 1 for i,c in enumerate(f)];return {'coefficients':f,'claim':'mod'},{'rows':[{'prime':2,'factors':fs}]}
    n=R.randrange(1,4);G=[[R.randrange(2) for _ in range(n)] for _ in range(R.randrange(1,3))];d=mindist(G,n) or 1
    ms=list(product((0,1),repeat=len(G)));w=next((m for m in ms if sum(sum(a*r[j] for a,r in zip(m,G))%2 for j in range(n))==d),ms[-1])
    return {'n':n,'G':G,'d':d,'claim':'plain'},{'witness':[list(w),[sum(a*r[j] for a,r in zip(w,G))%2 for j in range(n)]],'lower':table(G,n)}
def true(kind,q):
    if plant: return R.random()<.5
    if kind=='prime': return isprime(q['n'])
    if kind=='shortest': return dist(q['n'],q['s'],q['t'],q['edges'])==q['distance']
    if kind=='pell': return pell_least(q['d'])==(q['x'],q['y'])
    if kind=='planarity': return planar_true(q['n'],q['edges'])
    if kind=='polynomial': return irreducible(q['coefficients'])
    return mindist(q['G'],q['n'])==q['d']
names={r['kind']:r['name'] for r in json.load(open(sys.argv[1]+'/catalogue.json')) if r['kind']!='value'}
prog={k:json.load(open(f'{sys.argv[1]}/{n}/program.json')) for k,n in names.items()}
def one(a):
    kind,how,q,e=a
    try: doc,b,claim=shelf.make_start(prog[kind],kind,{'data':{'question':q,'evidence':e},'grant':{'W':25000,'C':25000}})
    except (ValueError,TypeError,KeyError,IndexError): return kind,how,'adapter refuses',a
    if ev.endswith('.js'): return kind,how,(b.decode(),claim),a
    r,_=run(ev,doc,60)
    if 'refused' in r or 'failure' in r: return kind,how,'evaluator: '+str(r)[:90],a
    return kind,how,shelf.meaning(r,claim) if 'result' in r else 'stop',a
jobs=[]
for kind in names:
    for _ in range(N):
        q,e=make(kind);h=R.choice(('right','cert spoilt','question spoilt'))
        if h=='cert spoilt': e=spoil(e)
        if h=='question spoilt': q=spoil(q)
        jobs.append((kind,h,q,e))
cnt=collections.Counter();false=[];missed=[]
def second(rows):
    import subprocess
    p=subprocess.run(['node',str(Path(__file__).parent/'second.mjs'),ev],input='\n'.join(r[2][0] for r in rows if type(r[2]) is tuple),capture_output=True,text=True)
    out=iter(p.stdout.splitlines())
    for k,h,m,a in rows:
        if type(m) is tuple:
            r=json.loads(next(out))
            m=('evaluator: '+str(r)[:90]) if 'refused' in r or 'failure' in r else shelf.meaning(r,m[1]) if 'result' in r else 'stop'
        yield k,h,m,a
with ThreadPoolExecutor(2) as ex:
    rows=ex.map(one,jobs)
    for kind,h,m,a in (second(list(rows)) if ev.endswith('.js') else rows):
        cnt[kind,h,m]+=1
        if h=='right' and not plant and m!='SHOWN' and m!='stop' and true(kind,a[2]): missed.append((m,a))
        if m=='SHOWN' and not true(kind,a[2]): false.append(a)
for k,v in sorted(cnt.items()): print(v,*k,sep=' | ')
print('SHOWN',sum(v for k,v in cnt.items() if k[2]=='SHOWN'),'FALSE CLAIMS SHOWN',len(false))
for a in sorted(false,key=lambda a:len(str(a)))[:4]: print(json.dumps(a))
print('true claims with an unspoilt certificate that were not shown',collections.Counter(a[0] for m,a in missed))
for x in sorted(missed,key=lambda a:len(str(a)))[:6]: print('  ',json.dumps(x))
