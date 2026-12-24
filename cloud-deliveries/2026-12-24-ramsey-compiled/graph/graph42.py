import subprocess,os,sys
from collections import Counter
H=os.path.dirname(os.path.abspath(__file__))
RED={1,2,7,10,12,13,14,16,18,20,21}
REC=[(4,5),(5,6),(6,7),(7,8),(13,14),(14,15),(15,16),(16,17),(23,24),(24,25),(30,31),(33,34),(39,40),(40,41),(41,42),(11,32)]
def cyc():
    m=[0]*43
    for a in range(43):
        for b in range(43):
            if a!=b and min((a-b)%43,(b-a)%43) in RED: m[a]|=1<<b
    return m
def recol(m,es):
    m=m[:]
    for a,b in es:
        assert m[a]>>b&1 and m[b]>>a&1,"recoloured edge must start red"
        m[a]^=1<<b; m[b]^=1<<a
    return m
del0=lambda m:[x>>1 for x in m[1:]]      # old vertex v -> v-1
def check(m):
    n=len(m)
    assert all(m[i]>>j&1==m[j]>>i&1 for i in range(n) for j in range(n)) and not any(m[i]>>i&1 or m[i]>>n for i in range(n))
    r=sum(bin(x).count("1") for x in m)//2
    return r,n*(n-1)//2-r
def count(ms):
    inp="\n".join(str(len(m))+" "+" ".join("%x"%x for x in m) for m in ms)
    o=subprocess.run([H+"/count5"],input=inp,capture_output=True,text=True,check=True).stdout
    return [tuple(map(int,l.split())) for l in o.splitlines()]
def comp(m):
    n=len(m);return [((1<<n)-1)^(1<<i)^x for i,x in enumerate(m)]
def isos(A,B):
    """all bijections p with A[i,j]=B[p i,p j]; vertex invariant = (degree, triangles, sorted neighbour degrees) then exact backtracking"""
    n=len(A);pc=lambda x:bin(x).count("1")
    def inv(M):
        base=[(pc(M[i]),sum(pc(M[i]&M[j]) for j in range(n) if M[i]>>j&1)) for i in range(n)]
        return [(base[i],tuple(sorted(base[j] for j in range(n) if M[i]>>j&1))) for i in range(n)]
    ia,ib=inv(A),inv(B)
    if Counter(ia)!=Counter(ib): return [],ia
    order=sorted(range(n),key=lambda i:Counter(ia)[ia[i]]);out=[]
    p={}
    def go(k):
        if k==n: out.append(tuple(p[i] for i in range(n)));return
        v=order[k]
        for w in range(n):
            if w not in p.values() and ia[v]==ib[w] and all((A[v]>>u&1)==(B[w]>>x&1) for u,x in p.items()):
                p[v]=w;go(k+1);del p[v]
    go(0);return out,ia
if __name__=="__main__":
    subprocess.run(["gcc","-O2","-o",H+"/count5",H+"/count5.c"],check=True)
    C=cyc();P=del0(C);G=del0(recol(C,REC))
    K=recol(C,REC);K2=recol(K,[(21,22)])
    names=["cyclic43","42 before recolouring","FINAL 42","43 with vertex 0 kept, 16 recoloured","same, also (21,22)"]
    ms=[C,P,G,K,K2]+[del0(recol(C,[e for e in REC if e!=f])) for f in REC]
    res=count(ms)
    for nme,m,r in zip(names,ms,res): print(nme,": red/blue edges",check(m)," (fivesets,redK5,blueK5)=",r)
    for f,r in zip(REC,res[5:]): print("omit recolouring",f,"->",r)
    open(H+"/rows42.txt","w").write("\n".join("0x%011x"%x for x in G)+"\n")
    for i,x in enumerate(G): print(i,"0x%011x"%x)
    a,ia=isos(G,G);print("Aut order",len(a),a[:4],"invariant classes",len(set(ia)))
    s,_=isos(G,comp(G));print("colour-swapping isos",len(s),"-> group with swap order",len(a)+len(s))
    a,_=isos(C,C);print("control: Aut(cyclic43) order",len(a),"; swap",len(isos(C,comp(C))[0]))
    a,_=isos(P,P);print("control: Aut(42 before) order",len(a))
