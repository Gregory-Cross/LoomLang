# Thirteen certificates written by hand by the second reader. Arguments: evaluator, folder of the 0346 delivery.
import json,subprocess,sys,glob
S,D=sys.argv[1:]; T=json.load(open(D+'/start-C1-iso-1.json'))
class Case(tuple): pass
def start(x):
    d=json.loads(json.dumps(T)); pool=d['pool']; pool={k:v for k,v in pool.items() if not k.startswith('v000')}
    memo={json.dumps(v):k for k,v in pool.items()}
    def put(v):
        if isinstance(v,int): e=v
        elif isinstance(v,Case): e=['case','claim',2,v[0],put(v[1])]
        else: e=['tuple',[put(a) for a in v]]
        k=json.dumps(e)
        if k not in memo: memo[k]='w%d'%len(memo); pool[memo[k]]=e
        return memo[k]
    d['admissions']={'H0':put(x)}; d['pool']=pool; return d
def ask(name,x,want):
    d=start(x); b=json.dumps(d).encode()
    p=subprocess.run([S,d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True)
    r=json.loads(p.stdout.splitlines()[-1])['projection'] if p.returncode==0 else p.stderr.decode()[:200]
    got=str(r.get('result',r) if isinstance(r,dict) else r); print('ok ' if got.startswith(want) else 'BAD',name,got)
def full(t): n=len(t); return (t,tuple(next(j for j in range(n) if t[i][j]==0) for i in range(n)),(),())
def cyc(n): return tuple(tuple((i+j)%n for j in range(n)) for i in range(n))
V4=tuple(tuple(i^j for j in range(4)) for i in range(4))
L5=((0,1,2,3,4),(1,0,3,4,2),(2,4,0,1,3),(3,2,4,0,1),(4,3,1,2,0)) # loop, x*x=0, not a group (order 5)
iso=lambda m:Case((0,m)); non=lambda *a:Case((1,a)); I=lambda n:tuple(range(n))
C4,V=full(cyc(4)),full(V4)
ask('C4 V4, order 2: 1 and 3',(C4,V,0,non(2,1,3)),'nonisomorphic.0')
ask('C4 V4, swapped counts',(C4,V,0,non(2,3,1)),'truth.0')
ask('C4 V4 by the identity map',(C4,V,0,iso(I(4))),'truth.0')
ask('C4 C4, map 0321',(C4,C4,0,iso((0,3,2,1))),'isomorphic.0')
ask('C4 C4, map 0213, no homomorphism',(C4,C4,0,iso((0,2,1,3))),'truth.0')
ask('constant map to 0 (homomorphism, no bijection)',(C4,V,0,iso((0,0,0,0))),'truth.0')
ask('loop of order 5 with itself',(full(L5),full(L5),0,iso(I(5))),'truth.0')
w=((0,0,0),(1,0,0),(2,0,1),(3,2,0),(4,3,0))
ask('the loop, generators mode',((L5,I(5),(1,2),w),)*2+(1,iso(I(5))),'truth.0')
ask('C1 C2, true counts of order 2',(full(cyc(1)),full(cyc(2)),0,non(2,0,1)),'truth.0')
g=(cyc(5),(0,4,3,2,1),(1,),tuple((i,max(i-1,0),0) for i in range(5)))
ask('C5 by one generator, map x to 2x',(g,g,1,iso(tuple(2*i%5 for i in range(5)))),'isomorphic.0')
bad=g[:3]+(tuple((i,i,0) for i in range(5)),)
ask('words that name themselves as parent',(bad,bad,1,iso(I(5))),'truth.0')
ask('a table for an entry',((((0,1),(1,(0,))),(0,1),(),()),full(cyc(2)),0,iso((0,1))),'')
ask('order 0',(((),(),(),()),)*2+(0,iso(())),'truth.0')
