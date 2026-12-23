"""Finite independent arithmetic checks of the paper envelopes; not the Loom runtime."""
import itertools,json,hashlib,re,sys
from pathlib import Path
D=Path(__file__).parent
A=Path(__file__).parent.parent
manifest=json.loads((A/'public-inputs.json').read_text())
assert len(manifest['files'])==19
for f in manifest['files']:
    b=(A/'inputs'/f['path']).read_bytes()
    assert hashlib.sha256(b).hexdigest()==f['sha256'], f['path']
print('Input SHA-256 match', len(manifest['files']))
def beta(x): return max(1,x.bit_length())
def ell(v):
    assert v>=1
    return (v+31)//32
def endpoints(w):
    return (0,1) if w==1 else (1<<(w-1),(1<<w)-1)
def q(a,b):
    assert a>=1 and b>=1
    m=max(a,b); p=beta(2*(a+b+2))
    return m,p,a+b+3*(m+1)+4*p,2*a+b+2*(m+1)+4*p,a+b+4+4*p+(2*m if a==b else 0)
def bn(v,N): return 1+N*(1+ell(v))+8*ell(v)
def bt(j,S,K,B):
    return 1+6*j+j*(S+1)+K*(1+j)+B
def ge(n,d,N,D):
    return n*D >= N*d
def model_scan(x,y,add):
    a,b=beta(x),beta(y)
    width=1; carry=0
    for i in range(max(a,b)):
        u,v=(x>>i)&1,(y>>i)&1
        if (u^v^carry)&1: width=i+1
        carry=((u+v+carry)>>1) if add else int(u<v+carry)
    return max(a,b)+carry if add else (1 if carry else width)
rat={};failed_old=[];width_pairs=invalid=representatives=0
def candidate(k,n,d,state):
    assert d>0
    if k not in rat or ge(n,d,rat[k][0],rat[k][1]):
        rat[k]=(n,d,state)
for a,b in itertools.product(range(41),repeat=2):
    if min(a,b)==0:
        # Source a1_price guards !a || !b; likewise order_quote.
        try: q(a,b)
        except AssertionError: invalid+=1
        else: raise AssertionError('zero header accepted')
        continue
    width_pairs+=1
    m,p,wa,ws,wc=q(a,b)
    n=min(a,b)
    assert wa==4*m+n+3+4*p and wa>=4*m+4+4*p
    assert ws==3*m+2+4*p+a+n
    assert ws>=3*m+2+4*p+2*n
    if ws<3*m+2+4*p+2*a: failed_old.append((a,b))
    assert (ws<3*m+2+4*p+2*a)==(a>b)
    assert 4*m<wa and 3*m<ws
    assert wc==((4*m+4+4*p) if a==b else a+b+4+4*p)
    assert wc<=4*m+4+4*p
    assert all(v<=min(wa,ws) for v in (p,m,a+b,ell(a),ell(m+1)))
    assert p<=wc
    if a==b: assert 4*m<wc and 2*m<=wc
    candidate('add-size-turns/w',m,wa,[a,b])
    candidate('sub-size-turns/w',m,ws,[a,b])
    candidate('compare-pairs/w',m if a==b else 0,wc,[a,b])
    for x,y in itertools.product(endpoints(a),endpoints(b)):
        representatives+=1
        assert beta(x)==a and beta(y)==b
        ca,cs=beta(x+y),beta(max(x-y,0))
        assert model_scan(x,y,True)==ca and model_scan(x,y,False)==cs
        assert ca<=m+1 and cs<=a
        assert ca<=wa and cs<=ws
        assert ca in ((m+1,) if a==b and a>=2 else (m,m+1))
        if a<b: assert cs==1
        elif a==b: assert 1<=cs<=max(1,a-1)
        elif a==b+1: assert 1<=cs<=a
        else: assert cs in (a-1,a)
        for N in (0,1,4):
            # Exact u inequalities after multiplication by W; X separated.
            assert bn(ca,N)<=wa*(1+2*N+8)
            assert bn(cs,N)<=ws*(1+2*N+8)
            assert p+m+a+b+2*ell(m+1)+32+bn(ca,N)<=wa*(64+2*N)
            assert p+m+a+b+2*ell(a)+2*ell(cs)+32+bn(cs,N)<=ws*(64+2*N)
        for S,K,B in itertools.product((0,1,4),repeat=3):
            assert p+(3*m if a==b else 0)+bt(1,S,K,B)<=wc*(12+S+2*K+B)
assert (width_pairs,invalid,representatives,len(failed_old))==(1600,81,6400,780)
print('Header pairs',width_pairs,'zero-header refusals',invalid,'endpoint value pairs',representatives)
print('Prior false inequality failures:',len(failed_old),'exactly a>b; first',failed_old[0])
for k,v in sorted(rat.items()): print('finite maximum (one maximizing pair)',k,v)
# Envelope controls: all widths in the requested positive range, arities
# as small abstract counters; no array creation proportional to any width-derived size.
compound=arity=memory=run=0
for j,S,K,B in itertools.product(range(41),(0,1,4),(0,1,4),(1,2,4)):
    w=2*j+1  # h>=1; minimal s=j
    assert bt(j,S,K,B)<=w*(8+S+K+B)
    assert j+1<=w
    if j==1: assert bt(1,S,K,B)<=3*(8+S+K+B)
    compound+=1
for j,i in itertools.product(range(41),repeat=2):
    w=2+beta(i)
    assert 64+ell(beta(i))<=66*w
    c=beta(j);w=1+c
    for N in (0,1,4):
        assert 64+ell(c)+bn(c,N)<=w*(80+2*N)
    assert c<=w
for k in range(1,41):
    assert sum(range(k))==k*(k-1)//2
    arity+=1
for sb,sk,sh,sp,sn,c in itertools.product((1,2,4),(1,2),(1,2),(1,2),(1,2),range(1,41)):
    Aform=max(sb+sk+8,sb+sh,sp+sn)
    assert sb+sk+8*ell(c)<=Aform*c
    assert sb+sh+(c-1)*(sp+sn)<=Aform*c
    memory+=1
for W in range(41):
    for Wp in range(W+1):
        for N,Cp in ((0,0),(Wp,Wp),(Wp//2,Wp)):
            K,As,M,A0,Atry,T,P0,E0,Kn,Kt,Bt=2,3,5,7,11,2,3,4,5,6,7
            lhs=A0+K*M*Wp+As*(N+1)+Atry+K*(1+2*T+2*(P0+E0+2*Cp)+Kn+Kt+Bt)
            rhs=(K*M+As+4*K)*W+A0+As+Atry+K*(1+2*T+2*(P0+E0)+Kn+Kt+Bt)
            assert lhs<=rhs
            run+=1
print('Compound envelope controls',compound,'get/length width controls',1681,'arity sums',arity,'memory envelope controls',memory,'run-bound substitution controls',run)
# Lexical loop census of direct inputs only, never evaluate branches.
def strip_c(s):
    def blank(m):return ''.join('\n' if x=='\n' else ' ' for x in m[0])
    return re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'',blank,s,flags=re.S)
out=[]
for f in manifest['files']:
    if not f['path'].endswith(('.c','.h')): continue
    b=(A/'inputs'/f['path']).read_text()
    s=strip_c(b)
    per=[]
    for m in re.finditer(r'\b(?:for|while)\s*\(',s):
        per.append((s.count('\n',0,m.start())+1,m[0].split('(')[0].strip()))
    print(f['path'],len(per))
    out.extend((f['path'],line,token) for line,token in per)
assert sum(f['path'].endswith(('.c','.h')) for f in manifest['files'])==8
(D/'LOOP-INDEX.tsv').write_text('path\tline\tkeyword\n'+''.join(f'{p}\t{l}\t{k}\n' for p,l,k in out),encoding='utf-8')
print('Direct C/header inputs 8; lexical for/while sites',len(out),'; historical 18-file control population not reread')
# Small normalized candidate start documents: E3 syntax, framing fields
# kept distinct from actual offer binding (not available from sealed inputs).
starts=[]
for w in range(1,5):
    u=0 if w==1 else 1<<(w-1)
    for tag,x,y in [('add',u,0),('sub',u,0),('sub',0,u),('compare',u,u)]:
        a,b=beta(x),beta(y);m,p,wa,ws,wc=q(a,b)
        price={'add':wa,'sub':ws,'compare':wc}[tag]
        value={'add':x+y,'sub':max(x-y,0),'compare':['case','order',3,1,'E']}[tag]
        c=2 if tag=='compare' else beta(value)
        pool={'X':x,'E':['tuple',[]]}
        ly='X' if x==y else 'Y'
        if ly=='Y':pool[ly]=y
        start={'id':f'candidate-{len(starts)+1:02d}','profile':'a3b-pair','definition':{'parameters':['x'],'sites':{'xread':['local','main.x'],'yread':['literal',ly],'op':['prim',tag,['xread','yread']]},'root':'op'},'pool':pool,'offered_value':'X','entry':'main','observer':'linked-exact','selection':['main','op',1],'schedule':'no-external-interruption','grant':{'W':price+3,'C':c}, 'expected':{'result':value,'work':price+3,'construction':c,'sizing_turns':m if tag!='compare' else 0,'compare_pairs':m if tag=='compare' else 0,'ordered_paid_sites':['main.entry','main.xread','main.yread','main.op']}}
        starts.append(start)
(D/'TINY-STARTS.json').write_text(json.dumps(starts,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Tiny normalized E3 candidate starts:',len(starts),'logical predictions only')
print('PASS desk arithmetic checks; all installed/native/physical work claims NOT RUN')
