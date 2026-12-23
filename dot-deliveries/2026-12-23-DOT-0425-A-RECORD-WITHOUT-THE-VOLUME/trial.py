import hashlib,json,statistics,random,time,resource
from pathlib import Path
N,L=120000,1000
PLANT=54321
def enc(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def num(i):return i.to_bytes(8,'big')
def H(tag,*p):
 h=hashlib.sha256(tag.encode())
 for x in p:h.update(num(len(x)));h.update(x)
 return h.digest()
def start(kind):return dict(i=0,v=0,live=[],frames=[],W=5*N,C=5*N,visits=[0]*10,next_name=1)
def step(s,kind):
 i=s['i']+1; v=(s['v']*3+i+kind)%65521
 live=s['live'][:]; frames=s['frames'][:]; name=s['next_name']; visits=s['visits'][:]; visits[kind]+=1
 if kind in (1,2,3,4,5,6,7,8,9):
  live.append([name, v]*(1+(kind%4)));name+=1
  if len(live)>2**kind:live.pop(0)
 if kind in (3,5,7,9):
  if i%4:frames.append([i,name,v])
  elif frames:frames.pop()
  if len(frames)>kind*3:frames.pop(0)
 s2=dict(i=i,v=v,live=live,frames=frames,W=s['W']-1,C=s['C']-(name!=s['next_name']),visits=visits,next_name=name)
 # Explicit repeated witness bytes model verbose private record, not Loom output.
 r=dict(i=i,kind=kind,old=s['v'],new=v,W=s2['W'],C=s2['C'],live_count=len(live),frame_count=len(frames),witness=(f'{v:04x}'*240))
 return s2,r
def Aof(k):return H('A',enc(dict(kind=k,N=N)),b'toy-v1',b'no-interruption',b'exact-toy',num(L))
def S(a,s):return H('S',a,num(s['i']),enc(s))
def leaf(a,j,u,v,su,sv,pu,pv):return H('L',a,num(j),num(u),num(v),S(a,su),S(a,sv),pu,pv)
def update(a,p,r):return H('E',a,num(r['i']),p,enc(r)+b'\n')
def tree(a,leaves):
 t=[leaves+[H('X',a,num(i)) for i in range(len(leaves),1<<(len(leaves)-1).bit_length())]]
 while len(t[-1])>1:t.append([H('T',*t[-1][i:i+2]) for i in range(0,len(t[-1]),2)])
 return t
def path(t,j):return [level[(j>>h)^1] for h,level in enumerate(t[:-1])]
def verify_path(x,j,path,root):
 for h,y in enumerate(path):x=H('T',y,x) if j>>h&1 else H('T',x,y)
 return x==root
def run(fault):
 a=Aof(0);s=start(0);p=H('P',a,S(a,s));cp=[(s,p)];leaves=[];nbytes=0;capture=hashlib.sha256()
 for i in range(1,N+1):
  s,r=step(s,0)
  if fault and i==PLANT:r['new']+=1
  b=enc(r)+b'\n';capture.update(b);nbytes+=len(b)
  p=H('E',a,num(i),p,b)
  if i%L==0:
   su,pu=cp[-1];leaves.append(leaf(a,i//L-1,i-L,i,su,s,pu,p));cp.append((s,p))
 t=tree(a,leaves)
 return a,cp,t,nbytes,capture.hexdigest()
def check(run,j):
 a,cp,t,_,_=run; su,pu=cp[j];sv,pv=cp[j+1]
 x=leaf(a,j,j*L,(j+1)*L,su,sv,pu,pv)
 assert verify_path(x,j,path(t,j),t[-1][0])
 for adj in [j-1,j+1]:
  if 0<=adj<len(cp)-1:
   au,ap=cp[adj];av,bp=cp[adj+1]
   y=leaf(a,adj,adj*L,(adj+1)*L,au,av,ap,bp)
   assert verify_path(y,adj,path(t,adj),t[-1][0])
 if j==0:assert su==start(0) and pu==H('P',a,S(a,su))
 s,p=su,pu
 for _ in range(L):
  s,r=step(s,0);p=update(a,p,r)
 return s==sv and p==pv
def differing(a,b):
 ta=a[2];tb=b[2];j=0
 assert ta[-1]!=tb[-1]; comparisons=0
 for h in range(len(ta)-2,-1,-1):
  comparisons+=1;j*=2
  if ta[h][j]==tb[h][j]:j+=1
 return j,comparisons
def locate(run,j):
 a,cp,t,*_=run;s,p=cp[j];pbad=p
 for _ in range(L):
  s,r=step(s,0);p=update(a,p,r)
  if r['i']==PLANT:r['new']+=1
  pbad=update(a,pbad,r)
  if p!=pbad:return r['i']
def main():
 print('Python toy, started',flush=True)
 g=run(False);f=run(True)
 for tag,r in [('healthy',g),('fault',f)]:
  a,cp,t,bytes_,digest=r
  assert bytes_>=100_000_000
  print(tag,dict(record_bytes=bytes_,record_sha256=digest,root=t[-1][0].hex(),checkpoint_bytes=sum(len(enc(x))+32 for x,p in cp),tree_bytes=sum(32*len(z) for z in t),terminal_state=cp[-1][0]),flush=True)
 assert g[1][-1][0]==f[1][-1][0] # same answer, distinct prefix
 sample=random.Random(425).sample(range(N//L),10)
 for j in sample:assert check(g,j) and (check(f,j)==(j!=PLANT//L))
 j,comp=differing(g,f);i=locate(f,j);assert i==PLANT and not check(f,j) and check(g,j)
 print('sample after roots (fixed reproducible seed not security randomness)',sample,'first differing span',j,'first transition',i,'comparisons',comp,'local_replay_max',L,flush=True)
 sizes=[]
 for k in range(10):
  s=start(k);ns=[len(enc(s))]
  for _ in range(1024):s,_=step(s,k);ns.append(len(enc(s)))
  sizes.append(dict(program=k,snapshots=len(ns),min=min(ns),median=statistics.median(ns),max=max(ns),last=ns[-1]))
 print('toy snapshot sizes',json.dumps(sizes),flush=True)
 print('peak_rss_KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
if __name__=='__main__':main()
