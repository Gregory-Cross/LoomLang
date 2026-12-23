import hashlib,json
def u(n):return n.to_bytes(8,'big')
def enc(x,lf=False):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')+(b'\n' if lf else b'')
def H(tag,*pieces):
    return hashlib.sha256(tag.encode('ascii')+b''.join(u(len(p))+p for p in pieces)).digest()
def hx(b):return b.hex()
# Fully specified toy deterministic rule, each transition costs (1,0).
# State complete: started x0,W10,C0; terminal iff x=3, no pending values.
def state(x):
    return dict(x=x,W=10-x,C=0,done=x==3)
def step(i):
    return dict(i=i,before=state(i-1),after=state(i),debit=[1,0])
N,L=3,2
start=enc({'x':0,'W':10,'C':0,'target':3})
A=H('A',start,b'toy-edition-1',b'serial',b'ordinary',u(L))
S=[H('S',A,u(i),enc(state(i))) for i in range(N+1)]
prefix=[H('P',A,S[0])]
for i in range(1,N+1):
    prefix.append(H('E',A,u(i),prefix[-1],enc(step(i),True)))
leaf=[]
for j in range(2):
    u0=min(j*L,N);v=min((j+1)*L,N)
    leaf.append(H('L',A,u(j),u(u0),u(v),S[u0],S[v],prefix[u0],prefix[v]))
root=H('T',*leaf)
print('A',hx(A))
for i in range(N+1):print('cut',i,enc(state(i)).decode(),hx(S[i]),hx(prefix[i]))
for j,x in enumerate(leaf):print('leaf',j,hx(x))
print('root',hx(root))
# Doubter asks stretch 1. Independently verify sibling (=leaf0), sizes,
# and exact replay. No false step or hash collision.
for j in range(2):
    u0=j*L;v=min((j+1)*L,N)
    checkpoint=state(u0)
    pp=prefix[u0]
    assert checkpoint['done']==False
    for i in range(u0+1,v+1):
        assert checkpoint['x']<3 and checkpoint['W']>=1
        checkpoint=state(checkpoint['x']+1)
        pp=H('E',A,u(i),pp,enc(step(i),True))
    assert pp==prefix[v] and H('S',A,u(v),enc(checkpoint))==S[v]
    actual=H('L',A,u(j),u(u0),u(v),S[u0],S[v],prefix[u0],prefix[v])
    assert actual==leaf[j] and H('T',*(leaf[:j]+[actual]+leaf[j+1:]))==root
print('both stretch proofs valid, exact observation',state(N)['x'])
for total in ([3,0],[8,0]):
    print('published total',total,'same root',root.hex(),'actual debit',10-state(N)['W'])
# Unequal lengths: one common full stretch, then a short final span vs a
# full final span. A buggy runner stalls twice before completing.
def trial(xs,L):
    A=H('A',enc({'x':0,'W':10,'C':0,'target':6}),b'toy-edition-1',b'serial',b'ordinary',u(L))
    N=len(xs)-1
    states=[dict(x=x,W=10-i,C=0,done=x==6) for i,x in enumerate(xs)]
    ss=[H('S',A,u(i),enc(s)) for i,s in enumerate(states)]
    pp=[H('P',A,ss[0])]
    records=[]
    for i in range(1,N+1):
        r=dict(i=i,before=states[i-1],after=states[i],debit=[1,0]);records.append(r)
        pp.append(H('E',A,u(i),pp[-1],enc(r,True)))
    leaves=[]
    for j in range((N+L-1)//L):
        a=j*L;b=min((j+1)*L,N)
        leaves.append(H('L',A,u(j),u(a),u(b),ss[a],ss[b],pp[a],pp[b]))
    return A,leaves,H('T',*leaves),records
a=trial([0,1,2,3,4,5,6],4)
b=trial([0,1,2,3,4,4,4,5,6],4)
assert a[0]==b[0] and a[1][0]==b[1][0] and a[1][1]!=b[1][1]
first=next(i+1 for i,(p,q) in enumerate(zip(a[3],b[3])) if p!=q)
print('N mismatch example first common leaf',hx(a[1][0]),'roots',hx(a[2]),hx(b[2]),'first unequal transition',first)
print('honest transition',enc(a[3][first-1]).decode())
print('buggy transition ',enc(b[3][first-1]).decode())
