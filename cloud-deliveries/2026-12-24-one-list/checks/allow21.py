"""allow21.py EVALUATOR REPO: the allowance of program 21 against runs. Right evidence must get 1 with exactly the allowance; then wrong evidence with long numbers, looking for one that it doesn't cover."""
import json,random,subprocess,sys,collections,concurrent.futures as F
EV,R=sys.argv[1:3]; doc=json.load(open(R+'/examples/21-colours/program.json'))
bits=lambda x:max(1,x.bit_length())
def allowance(n,k):
    a=n*(n-1)//2;b=k*(k-1)//2;r=max(1,n);l=bits(max(5,n));p=4*bits(4*l+4)
    get=5+5*n+k+5*a+3*b;cmp=31+21*n+9*k+9*a+5*b;sub=4*n+2*k+2*a+b;shr=2*n+3*a+b;band=n+3*a+b
    return (115+105*n+42*k+66*a+33*b+get*(2+l)+4*(1+l)+cmp*(4*l+4+p)+n*(4*r+4+4*bits(4*r+4))+sub*(5*l+2+p)+shr*(3*r+2*l+4*bits(2*(r+2)))+band*(r+4+4*bits(2*(r+3))),
            4*l+2*cmp+2*n+sub*l+shr*r+band)
CTX={'batch':'m','start':'s','context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},'builtin_pool':[]}
def run(data,W,C):
    d={**CTX,**json.loads(json.dumps(doc))}; pool=d.setdefault('pool',{}); lab={}
    for k,v in pool.items(): lab[json.dumps(v)]=k
    def put(v):
        if isinstance(v,list): v=['tuple',[put(x) for x in v]]
        elif v.bit_length()>3000: v=['natural',v.bit_length(),bin(v)[2:][::-1]]
        j=json.dumps(v)
        if j not in lab: lab[j]=f'q{len(lab)}'; pool[lab[j]]=v
        return lab[j]
    d['admissions']={'input':put(data)}; d.setdefault('selection',[d['program']['entry'],'entry',1]); d['offered']=['input']; d['grant']={'W':W,'C':C}
    b=json.dumps(d).encode(); p=subprocess.run([EV,f"{d['batch']}/{d['start']}",'ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=100)
    if p.returncode: return 'REFUSED '+p.stderr.decode()[:200],0,0
    q=json.loads(p.stdout.splitlines()[-1]); return json.dumps(q.get('projection',q),ensure_ascii=False),W,C
rng=random.Random(1)
def right(n,k):
    c=[rng.randrange(k) for _ in range(n)]; cl=rng.sample(range(n),k)
    for i,x in enumerate(cl): c[x]=i
    dens=rng.choice((0,.3,1)); rows=[0]*n
    for i in range(n):
        for j in range(i):
            if c[i]!=c[j] and (rng.random()<dens or i in cl and j in cl): rows[i]|=1<<j; rows[j]|=1<<i
    return [n,k,rows,c,sorted(cl)]
def one(q): W,C=allowance(q[0],q[1]); return q,run(q,W,C)[0]
if __name__=='__main__':
    print([allowance(*x) for x in((6,4),(10,4),(20,4),(50,5))])
    qs=[[0,0,[],[],[]],[1,1,[0],[0],[0]]]+[right(n,rng.randint(1,min(n,6))) for n in [1,2,3,4,5,6,7,8,9,10,12,15,16,17,20,25,31,32]*3]
    c=collections.Counter()
    with F.ThreadPoolExecutor(2) as ex:
        for q,o in ex.map(one,qs):
            ok='"1"' in o or 'returned' in o and ' 1' in o; c['1' if ok else o[:300]]+=1
    print(c)
    print('wrong evidence, right but for a row of D digits:')
    for D in (60,200,500,1000,5000,20000):
        q=right(4,2); q[2]=list(q[2]); q[2][0]|=1<<D; print(D,allowance(4,2),one(q)[1][:260])
    for D in (1000,5000,20000):
        q=right(4,2); q[3]=list(q[3]); q[3][0]=1<<D; print('colour',D,one(q)[1][:260])
