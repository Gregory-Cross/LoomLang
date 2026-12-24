# model counts: B's recurrence and variants
import json,sys
R={1,2,7,10,12,13,14,16,18,20,21}
rep=[(4,5),(5,6),(6,7),(7,8),(13,14),(14,15),(15,16),(16,17),(23,24),(24,25),(30,31),(33,34),(39,40),(40,41),(41,42),(11,32)]
def cyc(): return [sum(1<<j for j in range(43) if min((i-j)%43,(j-i)%43) in R) for i in range(43)]
def comp(r): n=len(r); return [((1<<n)-1)^x^(1<<i) for i,x in enumerate(r)]
cnt={}
def tick(k): cnt[k]=cnt.get(k,0)+1
def scan(r,n,k,i,C):           # B's
    tick('call')
    if k==0: return True
    if i>=n or n-i<k or C>>i==0: return False
    if C>>i&1:
        tick('include')
        if scan(r,n,k-1,i+1,C&r[i]): return True
    return scan(r,n,k,i+1,C)
def scan1(r,n,k,i,C):          # stop at k=1: a non-empty C is an answer
    tick('call')
    if C>>i==0 : return False
    if k==1: return True
    if C>>i&1:
        tick('include')
        if scan1(r,n,k-1,i+1,C&r[i]): return True
    return scan1(r,n,k,i+1,C)
def jump(r,n,k,C):             # take the lowest point of C at once
    tick('call')
    if C==0: return False
    if k==1: return True
    i=(C&-C).bit_length()-1; C&=C-1; tick('include')
    return jump(r,n,k-1,C&r[i]) or jump(r,n,k,C)
def run(f,*a):
    cnt.clear(); x=f(*a); return x,dict(cnt)
c=cyc(); g=[x for x in c]
for a,b in rep: g[a]^=1<<b; g[b]^=1<<a
g42=[x>>1 for x in g[1:]]; full=(1<<42)-1
tot={}
for name,f in (('B',lambda r:run(scan,r,42,5,0,full)),('k=1 stops',lambda r:run(scan1,r,42,5,0,full)),('jump',lambda r:run(jump,r,42,5,full))):
    print(name,'red',f(g42),'blue',f(comp(g42)))
# route through the cyclic graph
def listing(r,k,C,i=0,ch=()):   # lists all, index scan
    tick('call')
    if k==0: yield ch; return
    if C>>i==0: return
    if C>>i&1:
        yield from listing(r,k-1,C&r[i],i+1,ch+(i,))
    yield from listing(r,k,C,i+1,ch)
cnt.clear(); red=[(0,)+x for x in listing(c,4,c[0])]; print('cyclic red with 0:',len(red),red,dict(cnt))
cb=comp(c); print('cyclic blue with 0 (B scan)',run(scan,cb,43,4,0,cb[0]),'k1',run(scan1,cb,43,4,0,cb[0]),'jump',run(jump,cb,43,4,cb[0]))
gb=comp(g); m=((1<<43)-1)^1
s={'scan1':0,'jump':0}
for a,b in rep:
    C=gb[a]&gb[b]&m
    x,k=run(scan1,gb,43,3,0,C); y,q=run(jump,gb,43,3,C); assert not x and not y; s['scan1']+=k['call']; s['jump']+=q['call']
print('blue sets through a changed edge',s)
cnt.clear(); 
ts=set(tuple(sorted((x+t)%43 for x in red[0])) for t in range(43)); print(len(ts),'translates; not killed:',[t for t in ts if 0 not in t and not any(a in t and b in t for a,b in rep)])
print('--- cyclic route, jump')
def jlist(r,k,C,ch=()):
    tick('call')
    if C==0: return
    i=(C&-C).bit_length()-1; C&=C-1; tick('include')
    if k==1: yield ch+(i,)
    else: yield from jlist(r,k-1,C&r[i],ch+(i,))
    yield from jlist(r,k,C,ch)
cnt.clear(); L=[(0,)+x for x in jlist(c,4,c[0])]; print(len(L),dict(cnt))
F=(1<<43)-1; rot=lambda m,s:((m>>s)|(m<<(43-s)))&F    # bit t of rot(m,s) = bit t+s of m
K={}
for a,b in rep:
    for x,y in ((a,b),(b,a)): K[(y-x)%43]=K.get((y-x)%43,0)|1<<x
for x in L:
    dead=0
    for t in x: dead|=1<<((-t)%43)         # translates that contain the deleted point
    for p in x:
        for q in x:
            if p!=q: dead|=rot(K.get((q-p)%43,0),p)
    print(x,dead==F)
