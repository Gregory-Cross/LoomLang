"""usage: python3 t1113.py CLONE [fuzz-count-per-program=18] [seed=1] [log=t1113.txt]
Hand inputs (expected answer written here first, then recomputed a second way, then run),
fuzz of certificates, planted faults. Two evaluator processes at most, each with its own lock file."""
import sys,copy,random,re,subprocess,tempfile,time,json,threading,queue
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path
from lib import *
t0=time.time();HERE=Path(__file__).resolve().parent
S=Shelf(sys.argv[1]);N=int(sys.argv[2]) if len(sys.argv)>2 else 18;SEED=int(sys.argv[3]) if len(sys.argv)>3 else 1
LOG=open(HERE/(sys.argv[4] if len(sys.argv)>4 else 't1113.txt'),'w')
def say(*a,sep=' '):print(*a,sep=sep,flush=True);print(*a,sep=sep,file=LOG,flush=True)
TMP=Path(tempfile.mkdtemp(prefix='m1113-'));LOCKS=queue.Queue()
for i in(1,2):LOCKS.put(TMP/f'lock{i}')
def run(no,data,t=None):
    l=LOCKS.get()
    try:return S.run(no,data,l,t)
    finally:LOCKS.put(l)
def pool(jobs):
    with ThreadPoolExecutor(2) as ex:return list(ex.map(lambda j:run(*j),jobs))
def cli(no,args):
    l=LOCKS.get()
    try:
        p=subprocess.run([sys.executable,'-B',str(S.clone/'examples'/'run.py'),NAMES[no],'--lock',str(l)]+args,capture_output=True,text=True);return p.stdout+p.stderr
    finally:LOCKS.put(l)
bad=[]
def check(ok,what):
    if not ok:bad.append(what);say('  !!',what)

# ================= hand inputs: (program, name, data, page expects, program.json predicts) =================
Y,NO,X='shown','not shown','refused'
H=[]
def h(no,name,data,page,prog=None):H.append((no,name,data,page,prog or page))
K=lambda n:[(a,b) for a in range(n) for b in range(a+1,n)]
cube=[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
cp=[(3,3),(-3,3),(-3,-3),(3,-3),(1,1),(-1,1),(-1,-1),(1,-1)]
cc=plan_cert(8,cube,by_drawing(cp,cube));h(11,'cube',plan_data(8,cube,cc),Y)
octa=[e for e in K(6) if e not in((0,3),(1,4),(2,5))];ro=embed(6,octa);h(11,'octahedron',plan_data(6,octa,plan_cert(6,octa,ro)),Y)
mix=[(0,1),(1,2),(2,0),(3,4),(4,3),(4,4)];rm=embed(6,mix);cm=plan_cert(6,mix,rm)
h(11,'triangle + double edge with loop + isolated point, no face for the point',plan_data(6,mix,cm),Y)
c2=copy.deepcopy(cm);c2['faces'].append([]);h(11,'  same, outer face [] listed for the isolated point',plan_data(6,mix,c2),Y,NO)
h(11,'no points',plan_data(0,[],plan_cert(0,[],[])),Y);h(11,'3 points, no edges',plan_data(3,[],plan_cert(3,[],[[],[],[]])),Y)
k5=K(5);r5=best(5,k5);h(11,'K5, best rotation, honest lists',plan_data(5,k5,plan_cert(5,k5,r5)),NO)
F=orbits(k5,r5);big=max(F,key=len);G2=[f for f in F if f is not big]+[big[:2],big[2:]]
while len(G2)<7:b=max(G2,key=len);G2.remove(b);G2+=[b[:2],b[2:]]
h(11,'K5, faces cut up until there are 7',plan_data(5,k5,plan_cert(5,k5,r5,G2)),NO)
k33=[(a,b) for a in(0,1,2) for b in(3,4,5)];r33=best(6,k33);h(11,'K3,3, best rotation, honest lists',plan_data(6,k33,plan_cert(6,k33,r33)),NO)
c3=plan_cert(8,k33,r33+[[],[]]);c3['forest'][6]=[0,1,0];c3['forest'][7]=[0,1,0];h(11,'K3,3 + 2 isolated points booked to its part (8-9+3=2)',plan_data(8,k33,c3),NO)
k4=K(4);tor=[list(a) for a in next(r for r in rotations(4,k4) if eulers(4,k4,r)[max(comps(4,k4))]==0)] if True else 0
h(11,'K4, a rotation that lies on a torus',plan_data(4,k4,plan_cert(4,k4,tor)),NO)
c4=copy.deepcopy(cc);c4['forest'][0][2]=0;h(11,'cube, root with edge 0 in place of 12',plan_data(8,cube,c4),NO)

h(12,'x^5-4x+2, prime 2',eis_data([2,-4,0,0,0,1],2,0),Y)
h(12,'x^8-6x^3+10, prime 2',eis_data([10,0,0,-6,0,0,0,0,1],2,0),Y)
h(12,'x^4+x^3+x^2+x+1, prime 5, shift 1',eis_data([1]*5,5,1),Y)
h(12,'x+6, prime 3 (degree 1)',eis_data([6,1],3,0),Y)
h(12,'x^2+2, prime 2, shift 2 (input-1 with shift 2)',eis_data([2,0,1],2,2),Y,NO)
h(12,'x^2-4x+1, prime 3, shift 2',eis_data([1,-4,1],3,2),Y,NO)
h(12,'x^2+11, prime 11',eis_data([11,0,1],11,0),Y,NO)
h(12,'x^5+13x+26, prime 13',eis_data([26,13,0,0,0,1],13,0),Y,NO)
h(12,'x^4+4 = (x^2-2x+2)(x^2+2x+2), prime 2',eis_data([4,0,0,0,1],2,0),NO)
h(12,'x^4+4, prime 5, shift 1 (5 divides only the constant)',eis_data([4,0,0,0,1],5,1),NO)
h(12,'x^2+6, "prime" 6',eis_data([6,0,1],6,0),NO)
h(12,'x^2+4, mod 3',mod_data([4,0,1],[3]),Y)
h(12,'x^5+x^2+1, mod 2',mod_data([1,0,1,0,0,1],[2]),Y)
q2=[5,4,2,1,1] # searched below
rnd=random.Random(7)
while True:
    q2=[rnd.randint(-9,9) for _ in range(4)]+[1]
    if q2!=[1,0,-7,3,1] and sorted(map(len,fmod(q2,2)))==[2,4] and sorted(map(len,fmod(q2,3)))==[3,3]:break
h(12,f'{q2}, mod 2 (1+3) and mod 3 (2+2)',mod_data(q2,[2,3]),Y)
h(12,'x^7+x+1, mod 2 (irreducible there)',mod_data([1,1,0,0,0,0,0,1],[2]),Y,NO)
h(12,'x^2+1, mod 11',mod_data([1,0,1],[11]),Y,NO)
h(12,'x^2+4, mod 3, factor written [4,0,1] and not [1,0,1]',mod_data([4,0,1],[dict(prime=3,factors=[[4,0,1]])]),Y,NO)
h(12,'x^4+x^2+1 = (x^2+x+1)(x^2-x+1), honest rows 2,3',mod_data([1,0,1,0,1],[2,3]),NO)
h(12,'x^4+x^2+1, forged: irreducible mod 2',mod_data([1,0,1,0,1],[dict(prime=2,factors=[[1,0,1,0,1]])]),NO)
h(12,'(x^2+1)(x^3+2), forged row of x^5+x^2+1 mod 2',mod_data([2,0,2,1,0,1],[dict(prime=2,factors=[[1,0,1,0,0,1]])]),NO)
h(12,'x^4+x+2, mod 3, irreducible there',mod_data([2,1,0,0,1],[3]),Y,'no answer')

ham=[[1,0,0,0,0,1,1],[0,1,0,0,1,0,1],[0,0,1,0,1,1,0],[0,0,0,1,1,1,1]];h(13,'[7,4] Hamming, d=3',code_data(ham,7),Y)
h(13,'[7,4] Hamming, d=4 with a word of 4 ones',code_data(ham,7,4),NO);h(13,'[7,4] Hamming, d=2',code_data(ham,7,2),NO)
s63=[[1,0,0,0,1,1],[0,1,0,1,0,1],[0,0,1,1,1,0]];h(13,'[6,3], d=3',code_data(s63,6),Y)
e84=[r+[sum(r)%2] for r in ham];h(13,'[8,4] extended Hamming, d=4',code_data(e84,8),Y)
dep=[[1,1,0,0,1],[0,1,1,0,0],[1,0,1,0,1]];h(13,'3 rows, third = sum of the others, all 8 sums',code_data(dep,5),Y)
h(13,'  same, repeated words left out',code_data(dep,5,W=table(dep,5)[:4]),NO)
h(13,'zero row beside [1,1,1,1]',code_data([[0]*4,[1]*4],4),Y);h(13,'only a zero row, d=1',code_data([[0]*4],4,1),NO)
h(13,'no rows, d=1',code_data([],4,1),NO)
T=table(s63,6);i5=[1,0,1];w5=T[5]
s2=[[1,1,0,0,0,0],[1,1,1,1,1,1],[1,0,1,0,1,1]] # rows 0 and 2 needed? choose code whose lightest word is row0+row2
g3=[[1,1,1,1,0,0],[0,0,0,1,1,1],[1,1,1,0,0,0]];tt=table(g3,6)
h(13,'witness rows 0 and 2 as marks [1,0,1]',code_data(g3,6,wit=[[1,0,1],tt[5]]),Y)
h(13,'witness rows 0 and 2 as numbers [0,2]',code_data(g3,6,wit=[[0,2],tt[5]]),Y,NO)
h(13,'table with the last row changing fastest',code_data(s63,6,W=[T[int(f'{i:03b}'[::-1],2)] for i in range(8)]),NO)
h(13,'[10,5] code',code_data([[int(i==j) for j in range(5)]+[int(b) for b in f'{(11*i+7)%32:05b}'] for i in range(5)],10),Y)

say(f'# clone {S.clone}  evaluator sha256 {S.sha[:16]}  fuzz {N} seed {SEED}')
say('## printed inputs');[say('  '+l) for no in NAMES for l in cli(no,[]).splitlines()]
say('## hand inputs: page = what the page\'s words promise; read = what program.json does by reading')
def second(no,x):
    if no==11:return plan_ok(x)
    f=x['question']['coefficients'] if no==12 else None
    if no==13:return code_ok(x)
    return eis_page(f,x['evidence']['prime'],x['evidence']['shift']) if x['question']['claim']=='eisenstein' else mod_page(f,x['evidence']['rows'])
def claim_true(no,x):
    q=x['question']
    if no==11:return None if nrot(q['n'],q['edges'])>3*10**5 else embed(q['n'],q['edges']) is not None
    if no==12:return irreducible_Q(q['coefficients'])
    return dist(q['G'],q['n'])==q['d']
def cli_one(j):
    i,(no,name,data,page,read)=j;f=TMP/f'h{i}.json';f.write_text(json.dumps(dict(data=data,grant=dict(W=10**7,C=10**7))))
    return cli(no,['--input',str(f)]).strip()
truth=[claim_true(no,d) for no,_,d,_,_ in H];sec=[second(no,d) for no,_,d,_,_ in H]
with ThreadPoolExecutor(2) as ex:res=list(ex.map(cli_one,enumerate(H)))
hc=Counter()
for (no,name,d,page,read),tr,se,o in zip(H,truth,sec,res):
    got=NO if '| not shown' in o else Y if '| shown' in o else 'no answer' if 'No answer' in o else X
    gap='' if page==got else '   <-- differs from the page'
    if name.startswith(('  same, outer','witness rows 0 and 2 as n','x^2+4, mod 3, factor')):pass   # page silent: second way uses the strict reading
    else:check((page==Y)==se,f'second way disagrees with the written expectation: {name}')
    say(f'  {no} {name} | claim {tr} | page {page} | read {read} | got {got}{gap}   [{o.split(" | ",1)[-1] if no else ""}]')
    check(got==read,f'reading and run differ: {name}: {o}');check(not(got==Y and tr is False),f'FALSE CLAIM SHOWN {name}')
    hc[(no,{True:'true claim',False:'false claim',None:'claim not decided'}[tr],got)]+=1
for k,v in sorted(hc.items()):say('  count',*k,v)

# ================= the pages' "Try", and stated facts =================
say('## facts on the pages')
def inp(no,i):return json.loads((S.clone/'examples'/NAMES[no]/f'input-{i}.json').read_bytes())['data']
a=inp(11,1);a['evidence']['faces'][0][2]=5;b=inp(12,1);b['question']['coefficients'][0]=4;c=inp(13,1);c['question']['G'][0][0]=0
for no,z,r in zip((11,12,13),(a,b,c),pool([(11,a),(12,b),(13,c)])):say(f'  Try of {no}:',r['kind'],r['end']);check(r['kind']=='NOT_SHOWN',f'try {no}')
f=[1,0,-7,3,1]
def disc(f):
    n=len(f)-1;g=[i*c for i,c in enumerate(f)][1:];M=[[0]*i+f[::-1]+[0]*(n-2-i) for i in range(n-1)]+[[0]*i+g[::-1]+[0]*(n-1-i) for i in range(n)]
    M=[[Fraction(x) for x in r] for r in M];d=Fraction(1)
    for i in range(len(M)):
        p=next(j for j in range(i,len(M)) if M[j][i]);
        if p!=i:M[i],M[p]=M[p],M[i];d=-d
        d*=M[i][i]
        for j in range(i+1,len(M)):
            q=M[j][i]/M[i][i];M[j]=[x-q*y for x,y in zip(M[j],M[i])]
    return d*(-1)**(n*(n-1)//2)
say('  discriminant',disc(f),'= 183^2:',disc(f)==183**2,'| irreducible over Q:',irreducible_Q(f),'| reducible mod all primes < 60:',all(not irr_mod([c%p for c in f],p) for p in range(2,60) if is_prime(p)),'| mod 2',fmod(f,2),'mod 3',fmod(f,3))
check(disc(f)==183**2 and irreducible_Q(f) and irreducible_Q([4,0,1]),'facts')

# ================= fuzz =================
R=random.Random(SEED)
def leaves(x,p=()):
    if isinstance(x,int):yield p
    else:
        for i,y in (x.items() if isinstance(x,dict) else enumerate(x)):yield from leaves(y,p+(i,))
def lists(x,p=()):
    if isinstance(x,list):yield p
    if not isinstance(x,int):
        for i,y in (x.items() if isinstance(x,dict) else enumerate(x)):yield from lists(y,p+(i,))
def at(x,p):
    for i in p:x=x[i]
    return x
def damage(e,k):
    e=copy.deepcopy(e)
    for _ in range(k):
        how=R.choice('nnnndis')
        L=list(leaves(e)) if how=='n' else [p for p in lists(e) if p and (how=='i' or at(e,p))]
        if not L:continue
        p=R.choice(L)
        if how=='n':
            v=at(e,p);at(e,p[:-1])[p[-1]]=max(0,R.choice([v+1,v-1,v^1,0,R.randint(0,9)]))
        else:
            l=at(e,p);i=R.randrange(len(l)+(how=='i'))
            if how=='d':del l[i]
            elif how=='i':l.insert(i,copy.deepcopy(R.choice(l)) if l else 0)
            else:j=R.randrange(len(l));l[i],l[j]=l[j],l[i]
    return e
Z=[]   # (program, class, data, expected accept, claim true?)
def z_plan():
    while True:
        if R.random()<.35:
            n,E=R.choice([(5,k5),(6,k33)]);E=[e if R.random()<.5 else e[::-1] for e in E];R.shuffle(E)
            if n==5 and R.random()<.4:           # K5 with one edge subdivided
                a,b=E.pop();E+=[(a,5),(5,b)];n=6
        else:
            n=R.randint(1,6);E=[(R.randrange(n),R.randrange(n)) for _ in range(R.randint(1,8))]
        if nrot(n,E)<=8000:break
    good=embed(n,E)
    if good is None:
        r=best(n,E);e=plan_cert(n,E,r);x=plan_data(n,E,e);w=R.randrange(3)
        if w==1:                                  # cut faces up until the count fits
            F=orbits(E,r)
            while n-len(E)+len(F)<2:b=max(F,key=len);F.remove(b);i=R.randint(1,len(b)-1);F+=[b[:i],b[i:]]
            x['evidence']=plan_cert(n,E,r,F)
        if w==2:x['evidence']=damage(e,R.randint(1,3))
        return 11,'nonplanar graph',x,False
    if R.random()<.3:return 11,'planar, good certificate',plan_data(n,E,plan_cert(n,E,good)),True
    if R.random()<.35:
        r=[list(a) for a in good];[R.shuffle(a) for a in r];return 11,'planar, shuffled rotation, honest lists',plan_data(n,E,plan_cert(n,E,r)),True
    return 11,'planar, damaged certificate',plan_data(n,E,damage(plan_cert(n,E,good),R.randint(1,2))),True
def z_poly():
    w=R.random()
    if w<.3:                                      # Eisenstein by design, sometimes spoilt
        p=R.choice([2,2,3,3,5,7,11]);s=R.randint(0,2);n=R.randint(1,4);g=[p*R.choice([c for c in range(-6,7) if c%p])]+[p*R.randint(-2,2) for _ in range(n-1)]+[1]
        if R.random()<.35:g[R.randrange(n)]+=R.choice([1,-1,p])
        f=shift(g,-s);x=eis_data(f,p,s)
        if R.random()<.2:x['evidence']=damage(x['evidence'],1)
        return 12,'kind 1',x,irreducible_Q(f)
    n=R.randint(2,4)
    if w<.6:                                      # reducible, any certificate
        k=R.randint(1,n-1);f=pmul([R.randint(-4,4) for _ in range(k)]+[1],[R.randint(-4,4) for _ in range(n-k)]+[1])
        q=R.randrange(5);p=R.choice([2,3,5] if n<4 else [2])
        if q==0:return 12,'reducible, kind 1',eis_data(f,p,R.randint(0,1)),False
        if q==1:x=mod_data(f,[2,3] if n<4 else [2])
        if q==2:x=mod_data(f,[dict(prime=p,factors=[[c%p for c in f]])])
        if q==3:x=mod_data(f,[dict(prime=p,factors=[next(h for h in monics(p,n) if irr_mod(h,p) and R.random()<.7 or h==[p-1]*n+[1])])])
        if q==4:x=mod_data(f,[2]);x['evidence']=damage(x['evidence'],R.randint(1,2))
        return 12,'reducible, kind 2',x,False
    while True:
        f=[R.randint(-6,6) for _ in range(n)]+[1];ps=R.choice([[2],[3],[2,3],[5]] if n<4 else [[2],[2],[2,3]])
        x=mod_data(f,ps)
        if mod_page(f,x['evidence']['rows']):break
    if R.random()<.45:x['evidence']=damage(x['evidence'],1);return 12,'irreducible, damaged kind 2',x,True
    return 12,'irreducible, good kind 2',x,True
def z_code():
    while True:
        m=R.randint(1,3);n=R.randint(2,6);G=[[R.randint(0,1) for _ in range(n)] for _ in range(m)]
        if dist(G,n):break
    d=dist(G,n);x=code_data(G,n);w=R.random()
    if w<.25:return 13,'good certificate',x,True
    if w<.55:return 13,'damaged certificate',dict(question=x['question'],evidence=damage(x['evidence'],1)),True
    if w<.8:
        W=sorted({sum(a) for a in table(G,n)}|{d+1})[1:];v=R.choice(W);return 13,'d from another word',code_data(G,n,v),v==d
    G2=copy.deepcopy(G);G2[R.randrange(m)][R.randrange(n)]^=1;x['question']['G']=G2;return 13,'another G',x,dist(G2,n)==d
say('## fuzz')
def program_ok(no,x):
    ok=second(no,x)
    if ok and no==12:                              # limits read in program.json, not on the page
        e=x['evidence']
        if 'prime' in e:return e['prime'] in(2,3,5,7) and e['shift'] in(0,1)
        return len(x['question']['coefficients'])<=7 and all(r['prime'] in(2,3,5,7) for r in e['rows'])
    return ok
Z=[g() for g in(z_plan,z_poly,z_code) for _ in range(N)]
Z+=[(12,'kind 1',eis_data(f,p,0),t) for f,p,t in(([4,0,1],2,True),([-4,0,1],2,False),([-9,0,1],3,False),([27,0,0,1],3,False))]
exp=[(second(no,x),program_ok(no,x)) for no,_,x,_ in Z]
out=pool([(z[0],z[2]) for z in Z]);cnt=Counter();ends=Counter();dis=Counter()
for (no,cl,x,tr),(pg,pr),r in zip(Z,exp,out):
    k=r['kind'];cnt[(no,cl,'claim true' if tr else 'claim false','page accepts' if pg else 'page rejects',k)]+=1;ends[(no,k,r['end'][:50])]+=1
    if k in('SHOWN','NOT_SHOWN'):check((k=='SHOWN')==pr,f'fuzz: {no} {cl} read {pr} got {k} {json.dumps(x)}')
    elif k not in('REFUSED','NO ANSWER'):check(False,f'other ending {r}')
    elif k=='REFUSED':check(not pr,f'refused though good {json.dumps(x)}')
    if k=='SHOWN' and not tr:check(False,'FALSE CLAIM SHOWN '+json.dumps(x))
for k,v in sorted(cnt.items()):say('  ',v,*k,sep=' | ')
say('  endings:');[say('   ',v,*k,sep=' | ') for k,v in sorted(ends.items())]
say('  false claims shown:',sum(r['kind']=='SHOWN' and not z[3] for z,r in zip(Z,out)),'of',sum(not z[3] for z in Z),'false claims')

# ================= planted faults =================
say('## planted faults (each must be noticed)')
pl=[(z,r) for z,r in zip(Z,out) if r['kind'] in('SHOWN','NOT_SHOWN')]
def noticed(no,f):return sum((r['kind']=='SHOWN')!=f(z[2]) for z,r in pl if z[0]==no)
def fault(name,k):say(f'  {name}: {k} disagreements');check(k>0,'fault not seen: '+name)
fault('second way 11: number 0 asked for in place of 2',noticed(11,lambda x:plan_ok(x,0)))
def f12(x):
    if x['question']['claim']=='mod':return program_ok(12,x)
    e=x['evidence'];return e['prime'] in(2,3,5,7) and e['shift'] in(0,1) and eis_page(x['question']['coefficients'],e['prime'],e['shift'],False)
fault('second way 12: p^2 not looked at',noticed(12,f12))
fault('second way 13: least row of G in place of least word',noticed(13,lambda x:code_ok(x,lambda G,n:min(map(sum,G)))))
def plant(no,fn,site,new):
    t=copy.deepcopy(S.t[no]);t['program']['definitions'][fn]['sites'][site]=new;return t
P=S.t
def lit(no,v):return next(k for k,x in P[no]['pool'].items() if x==v)
er=P[11]['program']['definitions']['eulerRoot']['sites'];two=next(k for k,x in er.items() if x[0]=='literal' and P[11]['pool'][x[1]]==2)
t11=plant(11,'eulerRoot',two,['literal',lit(11,0)])
T3=lambda v:['literal',next(k for k,x in P[13]['pool'].items() if isinstance(x,list) and x[:2]==['case','truth'] and x[3]==v)]
t13=copy.deepcopy(P[13]);D=t13['program']['definitions']['plainPair'];L=[k for k,x in D['sites'].items() if x[0]=='call' and x[1]=='le' and D['sites'][x[2][0]][0]=='local'][0]
def reach(D,k):
    x=D['sites'][k];return [k]+[j for y in (x[2] if x[0]=='call' else []) for j in reach(D,y)]
for j in reach(D,L)[1:]:D['sites'].pop(j)
D['sites'][L]=T3(1)
t12=copy.deepcopy(P[12]);t12['program']['definitions']['f_irred']={'parameters':['f','p'],'sites':{'s0':['literal',lit(12,1)]},'root':'s0'}
g=next(d for no,n,d,_,_ in H if n.startswith('K5, best'));g2=next(d for no,n,d,_,_ in H if n.startswith('x^4+x^2+1, forged'));g3=code_data(ham,7,4)
for nm,r in zip(('11 with 0 in place of 2 in eulerRoot, honest K5 on a torus','12 with f_irred always 1, forged x^4+x^2+1','13 with the test d <= ones always true, Hamming d=4'),pool([(11,g,t11),(12,g2,t12),(13,g3,t13)])):
    say(f'  program {nm}: {r["kind"]} {r["end"][:80]}');check(r['kind']=='SHOWN','planted program fault not seen: '+nm)
say(f'## {"ALL AS PREDICTED" if not bad else str(len(bad))+" SURPRISES"}; {time.time()-t0:.0f} s')
