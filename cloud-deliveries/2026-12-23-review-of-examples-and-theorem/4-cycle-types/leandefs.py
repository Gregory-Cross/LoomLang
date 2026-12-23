"""Part C. (1) CycleType.lean definitions, translated word for word, against my own; (2) what each finite Lean theorem
says, read from its text and compared with TRIMMED.json; (3) gadgetOK translated, against my constants. leandefs.py D18 D24"""
import sys,json,re,ast,glob
from itertools import permutations
from perm import *
D18,D24=sys.argv[1:3]
get=lambda p,i:p[i] if 0<=i<len(p) else 0            # p[i]?.getD 0
value=lambda p,i:get(p,max(i-1,0))                    # Nat subtraction stops at 0
def iter_(p,k,i): return i if k==0 else value(p,iter_(p,k-1,i))
def inversionNumber(p): return sum(len([j for j in range(len(p)) if i<j and get(p,i)>get(p,j)]) for i in range(len(p)))
def majorIndex(p): return sum(i for i in range(len(p)) if 0<i and value(p,i)>value(p,i+1))
def isCycleRep(p,i): return all(i<=iter_(p,k,i) for k in range(len(p)))
def cycleLen(p,i): return next((k for k in range(1,len(p)+1) if iter_(p,k,i)==i),0)
def cycleType(p): return [cycleLen(p,i) for i in range(1,len(p)+1) if isCycleRep(p,i)]
def IsPermutation(n,p): return len(p)==n and len(set(p))==len(p) and all(1<=i<=n for i in p)
from itertools import product
tot=0;bad=0
for n in range(0,7):
    if n<=5: assert {p for p in product(range(n+2),repeat=n) if IsPermutation(n,p)}=={p for p in permutations(range(1,n+1))}
    for p in permutations(range(1,n+1)):
        w=[x-1 for x in p]; tot+=1
        bad+= not(tuple(sorted(cycleType(p)))==ctype(w) and inversionNumber(p)==inv(w) and majorIndex(p)==maj(w))
print("CycleType.lean definitions, permutations n<=6:",tot,"differences",bad); assert bad==0
f0=sum(sum(i-1 for i in range(len(p)) if 0<i and value(p,i)>value(p,i+1))!=maj([x-1 for x in p]) for p in permutations(range(1,6)))
f1=0
for p in permutations(range(1,6)):
    f1+= tuple(sorted(next((k for k in range(1,len(p)) if iter_(p,k,i)==i),0) for i in range(1,6) if isCycleRep(p,i)))!=ctype([x-1 for x in p])
print("PLANTS n=5: places counted from 0:",f0,"; search bound n-1 instead of n:",f1); assert f0 and f1
print("Target for n<=6:",all({tuple(sorted(cycleType(p))) for p in permutations(range(1,n+1)) if inversionNumber(p)==majorIndex(p)}=={tuple(sorted(a)) for a in partitions(n)} for n in range(1,7)))
# (2)
T=json.load(open(D18+'/TRIMMED.json')); st=[[tuple(s) for s in S] for _,S in T['states']]; ed={(i,o):j for i,o,j in T['edges']}
part={'22':[2,2],'33':[3,3],'G':[4]}
def args(s,k):
    out=[];i=0
    for _ in range(k):
        while s[i].isspace(): i+=1
        if s[i]=='[':
            d=0;j=i
            while True:
                d+=(s[j]=='[')-(s[j]==']'); j+=1
                if d==0: break
        else: j=re.compile(r'\S+').match(s,i).end()
        x=s[i:j]; out.append(x=='true' if x in('true','false') else ast.literal_eval(x)); i=j
    return out
seen={};core={};rootsL={};rows={};names=0;corefault=[]
cores=[[tuple(s) for s in json.loads(l)] for l in open(D24+'/ORIGINAL-CORES-01.jsonl')]
keys=[];chunks={}
for f in sorted(glob.glob(D24+'/lean-*/*.lean')):
    x=open(f).read()
    for m in re.finditer(r'^theorem (\w+) : (.*?):= by (decide|rfl)',x,re.M|re.S):
        nm,b=m[1],m[2]; names+=1
        if b.startswith('edgeOK'):
            src,dst,ps,gr,intr,pr,ga=args(b[6:],7); keys+=[(ps,g,intr) for g in ga]
            if nm.startswith('edge_'):
                _,i,o=nm.split('_'); i=int(i)
                assert src==st[i] and dst==st[ed[i,o]] and ps==part.get(o,[int(o)] if o.isdigit() else 0) and gr==(o=='G') and intr==(o in '4567G'),nm
                seen[i,o]=1
            elif nm.startswith('core_'):
                _,p,o=nm.split('_'); p=int(p); L=sum(part.get(o,[int(o)] if o.isdigit() else 0))
                assert src==cores[p] and dst==cores[(p+L)%2] and gr==(o=='G') and intr==(o in '4567G'),nm; core[p,o]=1
            else: assert src in cores and set(dst)<=set(cores[0]+cores[1]); chunks.setdefault((nm[:3],cores.index(src),tuple(ps),gr,intr),set()).update(dst)
        elif b.startswith('rootCover'):
            S,ps,ws=args(b[9:],3); o=nm[5:]; assert S==st[T['roots'][o]] and ps==part.get(o,[int(o)] if o.isdigit() else 0); rootsL[o]=1
        elif nm.startswith('row_'):
            l=ast.literal_eval(re.search(r'\((\[.*?\]) :',b)[1]); i=int(nm[4:]); O=['22','3','33','4','5','6','7','G']
            assert {O[a]:j for a,j in l}=={o:j for (q,o),j in ed.items() if q==i}; rows[i]=1
for (nm,p,ps,gr,intr),d in chunks.items(): assert d==set(cores[(p+sum(ps))%2]),nm
print("Lean texts:",names,"theorems; edge statements = table:",len(seen),"of 197; core:",len(core),"whole statements, chunk families complete:",len(chunks),"; roots",len(rootsL),"; rows",len(rows))
x=''.join(open(f).read() for f in glob.glob(D24+'/**/*.lean',recursive=True)); print("sorry/axiom/native_decide in the code:",re.findall(r'^\s*(?:axiom|opaque|unsafe)\b.*|\bsorry\b|by native_decide',x,re.M))
# (3)
def descs(w): return [i for i in range(len(w)) if 0<i and get(w,i-1)>get(w,i)]
def gadgetOK(parts,side,k,w,cut,internal,signs=True):
    L,a,A,C,de=k; ds=descs(w); d=int(cut in ds); l=int(0<cut and get(w,cut-1)>=cut); r=int(cut<len(w) and get(w,cut)<cut)
    c=len([v for v in w[:cut] if v>=cut]); j=len([i for i in ds if i>cut]); ii=w.index(cut-1) if side==1 else w.index(cut) if cut<len(w) else len(w)
    sg=0 if side==0 or not signs else (1 if ii<cut else -1) if side==1 else (-1 if ii<cut else 1)
    safe=side==0 or (side<=2 and parts==[4] and 0<cut<len(w) and ii not in(cut-1,cut))
    return ctype(w)==tuple(parts) and cut<=len(w) and (not internal or 0<cut<len(w)) and safe and L==len(w) and a==cut and A==2*c-j-r and C==inv(w)-sum(ds)+a*(d-l-r)+sg and de==len(ds)-d+l+r
def wrap(w,a,t,side):
    N=len(t); u=[v+N if v>=a else v for v in w[:a]]+[v+a for v in t]+[v+N if v>=a else v for v in w[a:]]
    if side: p,q=(a-1,a) if side==1 else (a+N-1,a+N); i,j=u.index(p),u.index(q); u[i],u[j]=u[j],u[i]
    return u
n=b=0;ts=[t for N in (1,2,3,4) for t in permutations(range(N)) if len(ctype(t))==1]
for ps,(k,w,a,side),intr in keys:
    assert gadgetOK(ps,side,k,w,a,intr); L,_,A,C,de=k
    for t in ts:
        u=wrap(w,a,t,side); n+=1; N=len(t)
        b+= not(inv(u)-maj(u)==inv(t)-maj(t)+A*N-a*len(descents(t))+C and len(descents(u))==len(descents(t))+de)
print("gadgets inside the Lean texts:",len(keys),"; checked on real words",n,"wrong",b)
print("PLANT sign left out: rejected",sum(not gadgetOK(ps,s,k,w,a,i,False) for ps,(k,w,a,s),i in keys),"of",sum(s>0 for ps,(k,w,a,s),i in keys),"growth gadgets")
# author's witness files against the same formula
M=json.load(open(D18+'/MAPS.json')); sd={None:0,'left':1,'right':2}; bad=[(o,i) for o,l in M.items() for i,(k,(w,a,s)) in enumerate(l) if not gadgetOK(part.get(o,[int(o)] if o.isdigit() else 0),sd[s],k,w,a,o in '4567G')]
W=json.load(open(D18+'/EDGE-WITNESSES.json')); 
def step(s,k): x,h,z=s;L,a,A,C,d=k;H=h+2*A-a; return (x+L-2*d,H,z+a*x+2*C-H*L)
def ew(M): return [q[:3] for q in W if ed[q[0],q[1]]!=q[2] or tuple(q[3]) not in st[q[0]] or tuple(q[4]) not in st[q[2]] or step(q[3],M[q[1]][q[5]][0])!=tuple(q[4])]
cov={};[cov.setdefault((q[0],q[1]),set()).add(tuple(q[4])) for q in W]
print("0318 MAPS.json wrong:",len(bad),"of",sum(map(len,M.values())),"; EDGE-WITNESSES wrong:",len(ew(M)),"of",len(W),"; all targets covered:",all(cov[e]==set(st[j]) for e,j in ed.items()))
used=sorted({(q[1],q[5]) for q in W}); hit=0
for o,i in used:
    M[o][i][0][3]+=1; hit+= bool(ew(M)) and not gadgetOK(part.get(o,[int(o)] if o.isdigit() else 0),sd[M[o][i][1][2]],M[o][i][0],M[o][i][1][0],M[o][i][1][1],o in '4567G'); M[o][i][0][3]-=1
print("PLANT one used map constant +1: caught",hit,"of",len(used))
