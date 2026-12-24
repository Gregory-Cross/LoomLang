"""signed.py EVALUATOR REPO [N]: N drawn programs of somebody else's. The ten definitions stand in a drawn order among others, in between a drawn number of
new definitions, which call them inside each other; inputs are signed, also minus zero (never before a compare). Python's int says what is due.
Then two conditions broken: the pool's "zero" is another number; `signed` has three cases."""
import json,random,subprocess,sys,collections,concurrent.futures as F
EV,R=sys.argv[1:3]; N=int(sys.argv[3]) if len(sys.argv)>3 else 200; LIB=json.load(open(R+'/docs/start/signed.json'))
S={'add':lambda a,b:a+b,'subtract':lambda a,b:a-b,'multiply':lambda a,b:a*b}
def one(t):
    seed,broken=t; r=random.Random(seed); d=json.loads(json.dumps(LIB)); defs=d['program']['definitions']; del defs['main']; pool=d['pool']; del pool['three'],pool['ten']
    lab={json.dumps(v):k for k,v in pool.items()}
    def put(v):
        j=json.dumps(v)
        if j not in lab: lab[j]=f'p{len(lab)}'; pool[lab[j]]=v
        return lab[j]
    num=lambda: r.choice([0,0,1,2,3,7,r.getrandbits(r.choice([4,33,150]))]); n=r.randint(1,4)
    inp=[r.choice([1,-1])*num() for _ in range(n)]; neg=[z<0 or z==0 and r.random()<.4 for z in inp]
    data=put(['tuple',[put(['case','signed',2,int(s),put(abs(z))]) for z,s in zip(inp,neg)]]) ; new=[]
    def build(name,k,helpers):
        """a definition of k signed values p.0.. (as a tuple); gives a function of the ints"""
        sites={}; c=[0]
        def site(e): c[0]+=1; sites[f's{c[0]}']=e; return f's{c[0]}'
        def ex(dp):
            """site, function, clean: can't be minus zero"""
            q=r.random()
            if dp==0 or q<.15:
                i=r.randrange(k); return site(['get',site(['local',name+'.p']),site(['literal',put(i)])]),(lambda v,i=i:v[i]),False
            if q<.25: z=num(); s=r.choice(['fromNat','negative']); return site(['call',s,[site(['literal',put(z)])]]),(lambda v,z=z,s=s:z if s=='fromNat' else -z),True
            if q<.60: o=r.choice(list(S)); a,b=ex(dp-1),ex(dp-1); return site(['call',o,[a[0],b[0]]]),(lambda v:S[o](a[1](v),b[1](v))),True
            if q<.68: a=ex(dp-1); return site(['call','negate',[a[0]]]),(lambda v:-a[1](v)),True
            if q<.76: a,b=ex(dp-1),ex(dp-1); return site(['call','difference',[site(['call','abs',[a[0]]]),site(['call','abs',[b[0]]])]]),(lambda v:abs(a[1](v))-abs(b[1](v))),True
            if q<.86:
                a=ex(dp-1); m=num()+1; j=r.random()<.5; t=site(['call','dividePositive',[a[0],site(['literal',put(m)])]]); g=site(['get',t,site(['literal',put(int(j))])])
                return (site(['call','fromNat',[g]]) if j else g),(lambda v:a[1](v)%m if j else a[1](v)//m),True
            if q<.95:
                a,b=ex(dp-1),ex(dp-1); o=ex(dp-1)
                A=a if a[2] else (site(['call','negate',[site(['call','negate',[a[0]]])]]),a[1]); B=b if b[2] else (site(['call','negate',[site(['call','negate',[b[0]]])]]),b[1])
                j=r.randrange(3); z=ex(dp-1); return site(['case_of',site(['call','compare',[A[0],B[0]]]),'order',[[j,o[0]]],z[0]]),(lambda v:o[1](v) if (A[1](v)>B[1](v))+(A[1](v)>=B[1](v))==j else z[1](v)),o[2] and z[2]
            if helpers: h,f=r.choice(helpers); return site(['call',h,[site(['local',name+'.p'])]]),f,True
            return ex(0)
        top=ex(4); root=site(['call','add',[top[0],site(['call','fromNat',[site(['literal','zero'])]])]]); new.append((name,{'parameters':['p'],'root':root,'sites':sites})); return top[1]
    hs=[]
    for i in range(r.randint(0,3)): hs.append((f'h{i}',build(f'h{i}',n,list(hs))))
    f=build('main',n,hs); it=list(defs.items())+new; r.shuffle(it); d['program']['definitions']=dict(it)
    d['admissions']['input']=data; d['grant']={'W':10**8,'C':10**8}; d['selection']=['main','entry',1]
    if broken=='zero': 
        k=next((k for k,v in pool.items() if v==4),None); pool['zero']=4; 
        if k: pool[k]=0
    if broken=='three cases': d['declarations']=[['signed',3]]; pool.update({k:['case','signed',3,*v[3:]] for k,v in pool.items() if isinstance(v,list) and v[1]=='signed'})
    b=json.dumps(d).encode(); p=subprocess.run([EV,'mine/signed','ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=60)
    z=f(inp); due=f'signed.{int(z<0)}({abs(z)})'
    if p.returncode or b'"projection"' not in p.stdout.splitlines()[-1]: return 'refused',(p.stderr+p.stdout)[-200:].decode()
    got=json.loads(p.stdout.splitlines()[-1])['projection'].get('result'); return ('as Python' if got==due else 'WRONG'),(seed,got,due)
for br,m in ((None,N),('zero',40),('three cases',10)):
    c=collections.Counter(); w=[]
    with F.ThreadPoolExecutor(2) as x:
        for k,z in x.map(one,[(s,br) for s in range(m)]): c[k]+=1; k!='as Python' and len(w)<2 and w.append(z)
    print('broken: '+br if br else 'conditions met',dict(c),*w,sep='\n  ')
