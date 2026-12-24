"""Makes a certificate for program 11 from edges and rotations. prints Lean lists darts, faces, forest"""
import sys, json
def cert(n, E, R):
    m=len(E); tail=lambda d:E[d//2][d%2]; opp=lambda d:d^1
    pos={d:(u,i) for u,r in enumerate(R) for i,d in enumerate(r)}
    assert sorted(pos)==list(range(2*m)) and all(pos[d][0]==tail(d) for d in pos)
    nxt=lambda d:(lambda u,i:R[u][(i+1)%len(R[u])])(*pos[opp(d)])
    F=[];fp={}
    for d in range(2*m):
        if d not in fp:
            f=[];x=d
            while x not in fp: fp[x]=(len(F),len(f)); f.append(x); x=nxt(x)
            F.append(f)
    A=[None]*n
    for r in range(n):
        if A[r] is None:
            A[r]=[r,0,m];q=[r]
            for u in q:
                for e,(a,b) in enumerate(E):
                    for x,y in((a,b),(b,a)):
                        if x==u and A[y] is None: A[y]=[r,A[u][1]+1,e];q.append(y)
    D=[[pos[d][0],pos[d][1],fp[d][0],fp[d][1],opp(d)] for d in range(2*m)]
    return D,F,A
if __name__=="__main__":
    n,E,R=json.loads(sys.argv[1]); print(*cert(n,E,R),sep="\n")
