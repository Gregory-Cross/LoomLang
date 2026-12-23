"""Prices: the author's 296 + 11 logged runs again, the site formula, and both bounds, also far beyond the author's sizes."""
from truth import *
from graphs import check
import random,gzip,base64,collections
# own generator, written from CHECKER.md and the shape of the delivered graphs; it must give the 12 delivered graphs exactly
def build(f):
    name,d,q=f; den,basis,rows,base,norm=expected(f); L=3+2*(len(den)+len(basis))+(2*(q+1) if norm else 0); S={}
    ctr=[0]
    def new(e=None):
        k='s%d'%ctr[0]; ctr[0]+=1
        if e is not None: S[k]=e
        return k
    lit=lambda n:new(['literal','n%d'%n]); binds=[new() for _ in range(L)]; loc=lambda i:new(['local','main.'+binds[i]])
    def summ(x):
        if len(x)==1: return x[0]
        h=len(x)//2; a=summ(x[:h]); b=summ(x[h:]); return new(['prim','add',[a,b]])
    def eq(a,b,good): c=new(['prim','compare',[a,b]]); z=lit(0); return new(['case_of',c,'order',[[1,good]],z])
    n0=3; n1=3+2*len(den); n2=n1+2*len(basis)
    E=[([(n0+2*i,1)],v) for i,(_,v) in enumerate(den)]+[([(n1+2*i,c) for i,c in enumerate(w) if c],r) for w,r in rows]
    if norm: E+=[([(n2,1)],1)]+[([(n2+2*j,j)],0) for j in range(1,q+1)]
    good=lit(1)
    for w,r in reversed(E):
        l=[o+(c<0) for o,c in w for _ in range(abs(c))]; t=[o+(c>0) for o,c in w for _ in range(abs(c))]
        a=summ([loc(o) for o in l]+[lit(max(0,-r))]); b=summ([loc(o) for o in t]+[lit(max(0,r))]); good=eq(a,b,good)
    for i,v in reversed(list(enumerate([IDX[name],*base]))): a=loc(i); b=lit(v); good=eq(a,b,good)
    for i in reversed(range(L)): a=loc(i); b=loc(i); good=eq(a,b,good)
    for i in reversed(range(L)):
        a=new(['local','main.p']); b=lit(i); S[binds[i]]=['let',new(['get',a,b]),good]; good=binds[i]
    a=new(['length',new(['local','main.p'])]); b=lit(L); good=eq(a,b,good)
    return {'entry':'main','definitions':{'main':{'parameters':['p'],'root':good,'sites':S}}}
def canon(g):      # names away: the tree from the root
    S=g['definitions']['main']['sites']; num={}
    def t(s):
        out=[]
        while 1:
            e=S[s]; k=e[0]
            if k=='let': v=t(e[1]); num[s]=len(num); out.append(('let',v)); s=e[2]
            elif k=='case_of': out.append(('case',t(e[1]),e[2],e[3][0][0],t(e[4]))); s=e[3][0][1]
            elif k=='prim': out.append((e[1],t(e[2][0]),t(e[2][1]))); return tuple(out)
            elif k=='local': n=e[1][5:]; out.append(('local',num.get(n,n))); return tuple(out)
            elif k=='get': out.append(('get',t(e[1]),t(e[2]))); return tuple(out)
            elif k=='length': out.append(('length',t(e[1]))); return tuple(out)
            else: out.append(tuple(e)); return tuple(out)
    return t(g['definitions']['main']['root'])
def bounds(g,v):
    S=g['definitions']['main']['sites']; M=len(S); b=max([1]+[bits(x) for x in v]+[bits(int(e[1][1:])) for e in S.values() if e[0]=='literal'])
    B=b+(M-1).bit_length(); return M,b,B,(M+1)*(5*B+3+4*bits(4*B+4)),(M+1)*max(B,2)
if __name__=='__main__':
    D0=A; bind=load('RUNS-BINDING.json'); raw=gzip.decompress(b''.join(base64.b64decode(open(os.path.join(A,x),'rb').read()) for x in bind['chunks']))
    log={r['start']:r for r in map(json.loads,raw.splitlines())}; bad=0; R={f:runner(graph(f)) for f in FAM+PRICE}; n=0; kinds=collections.Counter(); nat=0
    for x in load('PANEL.json'):
        f=(x['family'],x['degree'],x['claimdegree']); a=tuple(() if v=='tuple' else NONE if v=='case' else v for v in x['values']); r=R[f].run(a); l=log[x['start']]; n+=1
        res=l['result']; kinds[x['kind'],show(r[1])]+=1
        bad+= [r[2],r[3]]!=l['paid'] or show(r[1])!=str(res) or not l['bound_ok']
        if n%10==1: q=native(doc(graph(f),a)); nat+=1; bad+= q[:4]!=('result',str(res),*l['paid']) or q[4]!=r[4]
    print('panel replayed',n,'against the log, by the reference too',nat,'differences',bad); print(dict(kinds))
    v=tuple(valid(FAM[0])); print('short allowances',[native(doc(graph(FAM[0]),v,W,C)) for W,C in((0,500000),(4706,500000),(5000000,234),(4707,235))])
    print('own generator gives the delivered graph',sum(canon(build(f))==canon(graph(f)) for f in FAM+PRICE),'of 12')
    rng=random.Random(368); runs=over=0; worst=0; worstC=0; evb=0; natbad=natn=0
    SIZES=[(n,d,q) for n,_,_ in FAM for d in ((0,1,2,3) if n!='vandermonde' else (0,1,2)) for q in ((0,3,25) if DESC[n][7] else (-1,))]+[('row',d,0) for d in range(4,9)]+[('squares',4,40)]
    SIZES=[f for f in SIZES if f[1]>=(1 if f[0]=='squares' else 0)]; forms=0
    for f in SIZES:
        g=build(f); r=check(f,g); assert r[0]; assert r[5][0]==r[5][1]; forms+=1
        # the row and scalar-sum estimates of PRICE.md
        name,d,q=f; vs,Z,A_,B_,dl,D,base,norm=DESC[name]; den,basis,rows,_,_=expected(f); deg=lambda p:max(map(sum,p.d)); l1=lambda p:sum(map(abs,p.d.values())); s=len(vs); z=deg(Z)
        t=comb(d+s,s); T=max(d+z+max(deg(A_),deg(B_)),deg(B_)+deg(dl)); extra=len(den)+(1+q*(q+1)//2 if norm else 0)
        SS=sum(sum(map(abs,w)) for w,_ in rows)+extra
        assert len(rows)<=comb(T+s,s) and SS<=t*l1(Z)*(l1(A_)*2**(d+z)+l1(B_))+extra and t==len(basis)
        p=runner(g); v=valid(f); ns=len(den)
        for w in (0,1,3,8,64,1000,20000):
            for kind in ('all ones','drawn','wrong'):
                a=list(v)
                for i in range(3,len(a),2):
                    u=(2**w-1) if kind=='all ones' else rng.getrandbits(w) if w else 0
                    a[i]+=u; a[i+1]+=u
                if kind=='wrong': i=rng.randrange(3,len(a)); a[i]+=1+rng.getrandbits(w+1)
                x=p.run(tuple(a)); M,b,B,bw,bc=bounds(g,a); runs+=1; over+= x[2]>bw or x[3]>bc or x[4]>M+1
                if kind!='wrong':
                    assert x[1]==1; L=len(a); G=r[1]; evb+= x[4]!=1+M-2*G-L
                worst=max(worst,x[2]/bw); worstC=max(worstC,x[3]/bc)
                if w in(3,64) and kind=='drawn' and f in SIZES[::4]: natn+=1; natbad+= native(doc(g,tuple(a)))[1:]!=(show(x[1]),*x[2:])
        if f[0]=='row' and q==0: 
            M,b,B,bw,bc=bounds(g,v); x=p.run(tuple(v)); print('  row, degree',d,'padding 0: sites',M,'paid',x[2:4],'bound',(bw,bc))
    print('sizes',forms,'site formula, row count and scalar-sum estimates hold in all; runs',runs,'over a bound',over,'| largest share of the bound W %.3f C %.3f'%(worst,worstC))
    print('steps paid on the accepting path = 1 + M - 2(guards) - lanes: misses',evb,'| native controls',natn,'differences',natbad)
    # planted: a bound without the growth of sums must be caught
    g=build(('row',3,0)); a=valid(('row',3,0)); a=[x+(2**20000-1 if i>2 else 0) for i,x in enumerate(a)]; x=runner(g).run(tuple(a)); M,b,B,bw,bc=bounds(g,a); print('planted: C bound with one bit per step less than a fifth is exceeded:',x[3]>bc//5)
    print('tightness of the author\'s 12 price rows, bound over paid work:',sorted(round(l['boundW']/l['paid'][0],1) for l in log.values() if l['kind']=='price'))
