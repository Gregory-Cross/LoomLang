import hashlib,json
def u(n):
 if not 0<=n<2**64:raise ValueError('framing')
 return n.to_bytes(8,'big')
def e(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def H(t,*pieces):return hashlib.sha256(t.encode()+b''.join(u(len(x))+x for x in pieces)).digest()
def state(i,x,target):return dict(x=x,W=10-i,C=0,done=x==target,paid=[i,0])
def run(xs,L,target):
 n0=len(xs)-1
 A=H('A',e(dict(x=0,W=10,C=0,target=target)),b'fixed increment',b'R1 toy',b'toy1',b'serial',b'ordinary',u(L))
 states=[state(i,x,target) for i,x in enumerate(xs)]
 S=[H('S',A,u(i),e(s)) for i,s in enumerate(states)]
 P=[H('P',A,S[0])];rs=[]
 for i in range(1,n0+1):
  rs.append(e(dict(i=i,before=states[i-1],after=states[i],debit=[1,0]))+b'\n')
  P.append(H('E',A,u(i),P[-1],rs[-1]))
 n=max(1,(n0+L-1)//L); leaves=[]
 for j in range(n):
  a,b=min(j*L,n0),min((j+1)*L,n0)
  leaves.append(H('L',A,u(j),u(a),u(b),S[a],S[b],P[a],P[b]))
 t=leaves+[H('X',A,u(i)) for i in range(n,1<<(n-1).bit_length())]
 while len(t)>1:t=[H('T',*t[i:i+2]) for i in range(0,len(t),2)]
 def header(total):return H('M',A,u(n0),u(L),u(n),S[0],S[-1],P[0],P[-1],e(states[-1]['x']),e(total),t[0])
 def endpoint(total):return total==states[-1]['paid'] and states[-1]['done']
 return A,leaves,rs,header,endpoint
a=run([0,1,2,3],2,3)
assert a[3]([3,0])!=a[3]([8,0]) and a[4]([3,0]) and not a[4]([8,0])
print('R1 header binds headline total; independently false total rejected even with own valid header')
b,c=run([0,1,2,3,4,5,6],4,6),run([0,1,2,3,4,4,4,5,6],4,6)
assert b[0]==c[0] and b[1][0]==c[1][0]
# Replaying from shared cut4, not comparing first unmatched terminal.
first=next(i+1 for i in range(4,min(len(b[2]),len(c[2]))) if b[2][i]!=c[2][i]);assert first==5
print('R1 unequal length: first mismatch',first)
for x in [-1,2**64]:
 try:u(x)
 except ValueError:pass
 else:raise AssertionError('wrapped')
assert len(u(2**64-1))==8
print('R1 framing rejects integer overflows, accepts max uint64')
