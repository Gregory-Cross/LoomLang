"""Usage: python3 box.py AUTHOR_FOLDER   General sentences of ANSWERS.md on every input of a stated box (e3.py), then
wrong kinds, then wrong programs against the checks that EXERCISES.md gives. Native spot checks with LOOM_EVAL."""
import itertools,json,os,sys,pathlib,copy,collections
sys.path.insert(0,os.environ.get('E3_DIR') or str(pathlib.Path(__file__).resolve().parents[1]/'tools'))
import e3
from e3 import Case,NONE
A=pathlib.Path(sys.argv[1]); B=lambda n:n.bit_length() or 1
doc=lambda n:json.loads((A/'starts'/f'{n}.json').read_text())
prog=lambda n:e3.from_doc(doc(n))[0]
YES,NO=Case('truth',1,()),Case('truth',0,()); C=collections.Counter
def T(*xs): return (sum(x[0] for x in xs),sum(x[1] for x in xs))
P=lambda a,b:4*B(2*(a+b+2))
def add(x,y): a,b=B(x),B(y); return a+b+3*max(a,b)+3+P(a,b),B(x+y)
def sub(x,y): a,b=B(x),B(y); return 2*a+b+2*max(a,b)+2+P(a,b),B(max(x-y,0))
def cmp(x,y): a,b=B(x),B(y); return a+b+4+P(a,b)+(2*a if a==b else 0),2
def Wk(t):
    j=len(t); L=(1+B(j),B(j)); r=T((3,0),L,cmp(j,j)); s=0
    for i in range(j-1,-1,-1): r=T((8,0),L,cmp(i,j),(2+B(i),0),add(i,1),r,add(t[i],s)); s+=t[i]
    return r
def ex9(b): M=b+2; return 16+3*(5*M+3+4*B(4*M+4)),2*b+5
def ex9t(b): M=b+2; p=4*B(4*M+4); return 16+2*(5*M+3+p)+4*M+4+p,2*b+5
def ex10(j,b,plant=0): M=b+B(j); U=5*M+3+4*B(4*M+4); return 20+M+2*U+j*(11+2*M+3*U)-plant,j*(3*M+2)+M+4
print('== natural inputs')
p=prog('e02-6'); assert all(p.run(x)[:4]==('result',max(x,6),*T((4,0),cmp(x,6))) for x in range(3000)); print('ex2 max and price: x in 0..2999')
p=prog('e03-3'); r=T((3,0),cmp(0,0)); s=0
for n in range(0,301):
    if n: r=T((6,0),cmp(n,0),sub(n,1),r,add(n,s)); s+=n
    assert p.run(n)[:4]==('result',s,*T((3,0),r)),n
print('ex3 sum and recurrence P(n): n in 0..300; fits 10000/1000 up to n =',max(n for n in range(301) if p.run(n,10000,1000)[0]=='result'))
p=prog('e04-1'); n=0
for j in range(5):
    for t in itertools.product((0,1,2,3,4,7,8),repeat=j): n+=1; assert p.run(t)[:4]==('result',sum(t),*T((4,0),Wk(t)))
print('ex4 sum and B(t,i): tuples of length 0..4 over 0,1,2,3,4,7,8:',n)
p7,p8,p10=prog('e07-6-3'),prog('e08-6-2'),prog('e10-0')
c=C()
for n in range(200):
    for q in range(100):
        for p_,k,f in((p7,2,15),(p8,3,16)):
            x=p_.run((n,q)); y=x[1]==YES; assert y==(n==k*q) and (y or x[1]==NO); c[k,y]+=1
            w=T((f,0),add(q,q),cmp(2*q,n)) if k==2 else T((f,0),add(q,q),add(2*q,q),cmp(3*q,n)); assert x[2:4]==w
print('ex7, ex8 yes exactly at n = 2q, n = 3q, and the price: n 0..199, q 0..99, (factor, yes): count',dict(c))
print('== ex9: greatest price over ALL pairs of at most b bits, against the grants')
for b in range(1,8):
    top=[0,0]; at=None; stops=C()
    for n in range(2**b):
        for q in range(2**b):
            x=p8.run((n,q)); 
            if x[2]>top[0]: top[0]=x[2]; at=(n,q)
            top[1]=max(top[1],x[3])
            stops[p8.run((n,q),*ex9(b))[0]]+=1
    print('b',b,'greatest',tuple(top),'first at',at,'grant',ex9(b),'tighter',ex9t(b),dict(stops)); assert all(top[i]<=ex9t(b)[i] for i in(0,1))
def cost(b): # by widths: q of width b with 2q, 3q of greatest width, n of any width <=b
    q=2**b-1; return max(T((16,0),add(q,q),add(2*q,q),cmp(3*q,2**w-1))[0] for w in range(1,b+1))
assert all(cost(b)<=ex9t(b)[0]<=ex9(b)[0] and 2*b+5==2+B(2*(2**b-1))+B(3*(2**b-1)) or b==1 for b in range(1,600)); print('q = 2^b - 1 by hand formula: under both bounds for b 1..599; construction 2b + 5 is met exactly for b >= 2')
print('planted: grant one below the greatest at b = 3:',C(p8.run((n,q),127,11)[0] for n in range(8) for q in range(8)),' C 10:',C(p8.run((n,q),160,10)[0] for n in range(8) for q in range(8)))
print('== ex10: the general bound, all tuples of length j over all b-bit fields, all b-bit n')
for b,js in((1,range(8)),(2,range(6)),(3,range(4))):
    for j in js:
        n=0; top=[0,0]
        for t in itertools.product(range(2**b),repeat=j):
            for m in range(2**b):
                x=p10.run((t,m)); n+=1; top=[max(top[0],x[2]),max(top[1],x[3])]
                assert x[1]==(YES if sum(t)==m else NO) and x[2]<=ex10(j,b)[0] and x[3]<=ex10(j,b)[1] and x[2:4]==T((16,0),Wk(t),cmp(sum(t),m))
        print('b',b,'j',j,'inputs',n,'greatest',tuple(top),'bound',ex10(j,b))
print('ex10 j 3 b 4 bound',ex10(3,4))
print('== wrong kinds')
atoms=[0,1,2,3,(),NONE,Case('option',1,3),Case('order',1,()),YES,NO,(1,),(1,2),((),),(NONE,),(3,(1,))]
box=atoms+[t for j in(1,2) for t in itertools.product(atoms,repeat=j)]+[(a,b,c_) for a in atoms for b in atoms for c_ in(0,())]
isn=lambda v:type(v) is int
def tot(name,ok,yes,lim=(100000,100000)):
    p=prog(name); k=C(); odd=[]
    for v in box:
        x=p.run(v,*lim); shape='promised shape' if ok(v) else 'other shape'
        res=e3.show(x[1]) if x[0]=='result' and not isn(x[1]) else x[0]+(' number' if isn(x[1]) else '')
        k[shape,res if len(res)<14 else 'other value']+=1
        if not ok(v) and x[1]==YES: odd.append(e3.show(v))
    print(name,dict(k)); 
    if odd: print('   yes on another shape:',len(odd),odd[:6])
pair=lambda v:type(v) is tuple and len(v)==2
tot('e02-6',isn,None); tot('e03-3',isn,None); tot('e04-1',lambda v:type(v) is tuple and all(map(isn,v)),None); tot('e06-0',lambda v:type(v) is Case and v.c=='option' or isn(v),None)
for n in('e07-6-3','e08-6-2'): tot(n,lambda v:pair(v) and isn(v[0]) and isn(v[1]),None)
tot('e10-0',lambda v:pair(v) and type(v[0]) is tuple and all(map(isn,v[0])) and isn(v[1]),None)
print('inputs in the box',len(box))
print('== wrong programs against the checks as EXERCISES.md gives them')
def mut(base,edit):
    d=doc(base); edit(d['program']['definitions'],d['pool']); return d
def run(d,v):
    p=e3.from_doc(d)[0]; r=p.run(v,10**5,10**5)
    nd=e3.start(d['program'],{k:x for k,x in d['pool'].items()},[],v,10**5,10**5); nd['program']['entry']='main'
    q=e3.native(nd); assert q[0]==r[0] and q[1]==e3.show(r[1]) and q[2:4]==r[2:4],(q,r); return r[1]
def trial(ex,what,d,checks,extra):
    p=all(run(d,v)==w for v,w in checks); f=[(e3.show(v),'gives',e3.show(run(d,v)),'should be',e3.show(w)) for v,w in extra if run(d,v)!=w]
    print(f'ex{ex} {what}: passes the checks: {p}; caught by the proposed input: {f}')
t=lambda x:YES if x else NO
def le(D,P): D['main']['sites']['look']=['case_of','test','order',[[0,'no']],'yes']
C7=[((6,3),YES),((6,2),NO),((7,3),NO)]; C8=[((6,2),YES),((6,1),NO),((7,2),NO),((0,0),YES)]
trial(7,'yes unless less (n at most 2q)',mut('e07-6-3',le),C7,[((5,3),NO)])
trial(8,'yes unless less (n at most 3q)',mut('e08-6-2',le),C8,[((5,2),NO)])
def plus3(D,P): D['main']['sites']['q2']=['literal','three']
trial(7,'q + 3 in place of q + q',mut('e07-6-3',plus3),C7,[((5,3),NO),((4,2),YES)])
def const7(D,P): D['pick']['sites']['found']=['literal','seven']
trial(6,'the number 7 in place of v',mut('e06-0',const7),[(Case('option',1,7),7),(NONE,0),(7,0)],[(Case('option',1,5),5)])
def nine(D,P): P['nine']=9; D['main']['sites']['rest']=['literal','nine']
trial(2,'the number 9 in place of the input',mut('e02-6',nine),[(2,6),(6,6),(9,9)],[(12,12)])
def sq(D,P):
    # length(t) added length(t) times: the square of the length, the fields are never read
    s=D['walk']['sites']; s['field']=['length','t2']; del s['i2']
trial(4,'length times length',mut('e04-1',sq),[((),0),((2,5,2),9),((1,),1)],[((5,),5),((2,5,1),8)])
print('controls: the right programs pass'); trial(7,'right',doc('e07-6-3'),C7,[((5,3),NO)]); trial(8,'right',doc('e08-6-2'),C8,[((5,2),NO)])
def ge(D,P): D['main']['sites']['look']=['case_of','test','order',[[2,'no']],'yes']
trial(7,'yes unless greater (caught)',mut('e07-6-3',ge),C7,[((5,3),NO)])
