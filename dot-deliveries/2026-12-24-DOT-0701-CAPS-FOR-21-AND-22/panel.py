"""Freeze 30 ordinary typed mathematical examples per exact graph.
No hostile shapes, resource-limit or fault probes."""
import hashlib,json,pathlib,sys
D=pathlib.Path(sys.argv[1]);D.mkdir();rows=[]
def bits(n):return max(1,n.bit_length())
def emit(kind,x,w,c,expect,description):
 name=f'{kind}-{sum(r["kind"]==kind for r in rows):02d}'
 assert w<=10_000_000 and c<=10_000_000
 offer={'data':x,'grant':{'W':w,'C':c}}
 p=D/(name+'.json');p.write_text(json.dumps(offer,sort_keys=True)+'\n')
 rows.append(dict(kind=kind,file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),grant=[w,c],expected=expect,description=description))
def color(n,k,G,C,Q,desc):
 B=max(3,bits(n),bits(k),*(bits(x) for x in G+C+Q))
 N=n+1;K=k+1;T=1+2*N+2*N*N+K+K*K
 assert k<=n and len(G)==len(C)==n and len(Q)==k and all(q<n for q in Q)
 assert all(g<2**n and not ((g>>i)&1) and all(((g>>j)&1)==((G[j]>>i)&1) for j in range(n)) for i,g in enumerate(G))
 assert all(0<=c<k for c in C)
 proper=all(C[i]!=C[j] for i in range(n) for j in range(i) if (G[i]>>j)&1)
 clique=all(Q[i]>Q[j] and (G[Q[j]]>>Q[i])&1 for i in range(k) for j in range(i))
 expected=1 if proper and clique else 4 if not proper else 5
 emit('colors',[n,k,G,C,Q],5000*(B+1)*T+1,250*(B+1)*T,expected,desc)
def split(n,k):
 G=[((1<<k)-1)^(1<<i) if i<k else 0 for i in range(n)]
 C=list(range(k))+[0]*(n-k)
 return G,C,list(range(k))
for n in range(1,6):
 for k in range(1,n+1):
    color(n,k,*split(n,k),'clique plus isolated vertices, right evidence')
for n in range(2,6):
 for k in range(2,n+1):
    G,C,Q=split(n,k);C[1]=0;color(n,k,G,C,Q,'mathematically wrong colouring')
for n,k in [(2,2),(3,2),(3,3),(4,2),(5,3)]:
    G,C,Q=split(n,k);Q[1]=0;color(n,k,G,C,Q,'mathematically wrong clique')
def out(n,gs,j):
    xs=[(j>>i)&1 for i in range(n)]
    for op,a,b in gs:
        assert 0<=op<4 and a<len(xs) and b<len(xs) and (op!=3 or a==b)
        xs.append((xs[a]&xs[b]) if op==0 else (xs[a]|xs[b]) if op==1 else (xs[a]^xs[b]) if op==2 else 1-xs[b])
    return xs[-1]
def circuit(n,A,C,desc):
 s=len(A)+len(C);N=2**n;B=max(3,N+1,bits(n+s+1),*(bits(x) for gs in (A,C) for g in gs for x in g));D=n+s+1
 R=9+3*s+3*n+n*(n+1)+2*s*D
 bad=[j for j in range(N) if out(n,A,j)!=out(n,C,j)]
 expected='circuit.0(⟨⟩)' if not bad else f'circuit.1({bad[0]})'
 emit('circuits',[n,A,C],20000*(B+1)*R+1,500*(B+1)*R,expected,desc)
# 15 true circuit identities, commutation and idempotence controls.
for op in range(3):
 for a,b in [(0,0),(0,1),(1,0),(1,1)]:
    circuit(2,[[op,a,b]],[[op,b,a]],'commutation')
for a in [0,1]:circuit(2,[[3,a,a]],[[3,a,a]],'identical negations')
circuit(1,[[0,0,0]],[[1,0,0]],'idempotence')
# 15 genuinely distinct truth functions.
for a,b in [(0,1),(1,0),(0,0),(1,1)]:
 circuit(2,[[0,a,b]],[[2,a,b]],'AND versus XOR')
 circuit(2,[[1,a,b]],[[2,a,b]],'OR versus XOR')
for a,b in [(0,1),(1,0)]:circuit(2,[[0,a,b]],[[1,a,b]],'AND versus OR')
for a in [0,1]:
 circuit(2,[[3,a,a]],[[0,a,a]],'NOT versus identity')
 circuit(2,[[3,a,a]],[[2,a,a]],'NOT versus zero')
circuit(1,[[3,0,0]],[[0,0,0]],'one-input negation versus identity')
assert len(rows)==60 and sum(r['kind']=='colors' for r in rows)==30 and sum(r['kind']=='circuits' for r in rows)==30
(D.parent/'PANEL-FREEZE.json').write_text(json.dumps(rows,indent=2)+'\n')
