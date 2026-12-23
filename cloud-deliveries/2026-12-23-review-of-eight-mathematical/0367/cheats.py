"""Consistent cheats: each breaks one obligation and makes everything after it fit. Mutations of fields."""
from hom import *
from itertools import permutations
def put(x,i,y): return x[:i]+(y,)+x[i+1:]
def deep(x,path,y): return y if not path else put(x,path[0],deep(x[path[0]],path[1:],y))
def fin(n,E,TR,F,nt,M,**k):
    A,S,R,cl=finish(len(TR),TR,F,nt,M,**k); return (n,E,TR,F,nt,A,S,R,cl)
def mat(TR,nt,s=(1,-1,1)): return [[s[0]*(t[3]==i)+s[1]*(t[4]==i)+s[2]*(t[5]==i) for t in TR] for i in nt]
CLAIMS=[(),(0,),(1,),(2,),(3,),(1,1),(2,2),(1,2),(4,),(NONE,),((),),(2,0)]
def claims(cl):
    for j in range(3):
        for d in (-2,-1,1,2):
            if cl[j]+d>=0: yield 'claim-count',put(cl,j,cl[j]+d)
    for a,b in ((0,1),(1,2),(0,2)):
        for s,t in ((1,1),(1,-1),(-1,1),(-1,-1)):
            if cl[a]+s>=0 and cl[b]+t>=0: yield 'claim-two-counts',put(put(cl,a,cl[a]+s),b,cl[b]+t)
    for t in CLAIMS+[cl[3]+(1,),(1,)+cl[3],cl[3]+(0,),cl[3]+(2,),cl[3][1:],cl[3][:-1],cl[3][::-1],cl[3]+cl[3][-1:]]:
        if t!=cl[3]: yield 'claim-torsion',put(cl,3,t); yield 'claim-torsion',(cl[0],max(cl[1]-1,0),cl[2],t)
    yield 'claim-shape',cl+(0,); yield 'claim-shape',cl[:3]; yield 'claim-shape',cl[3]
    for j in range(3): yield 'claim-kind',put(cl,j,NONE); yield 'claim-kind',put(cl,j,()); yield 'claim-kind',put(cl,j,z(cl[j]))
    yield 'claim-kind',put(cl,3,0); yield 'claim-kind',put(cl,3,NONE)
def cheats(n,E,T,rng,limit=6,F0=None):
    pick=lambda s:(lambda l:l if len(l)<=limit else rng.sample(l,limit))(list(s))
    x=build(n,E,T,F=F0); _,_,TR,F,nt,A,S,R,cl=x; e=len(E); M=unz(A)
    for k,c in claims(cl): yield k,put(x,8,c)
    x0=build(n,E,T,maxsteps=0,F=F0)
    for k,c in claims(cl): yield k,put(x0,8,c)
    ch={v:[] for v in range(n)}
    for v,f in enumerate(F):
        if f[1]: a,b=E[f[2]]; ch[a+b-v].append(v)
    def sub(v): return [v]+[w for c in ch[v] for w in sub(c)]
    for v in pick(v for v in range(n) if F[v][1]):      # one component cut in two
        G=list(F); d=F[v][1]
        for w in sub(v): G[w]=(v,F[w][1]-d,F[w][2] if w!=v else e)
        N=tuple(sorted(nt+(F[v][2],))); yield 'forest-split',fin(n,E,TR,tuple(G),N,mat(TR,N))
        yield 'forest-split-edge-not-listed',fin(n,E,TR,tuple(G),nt,M)
        for lab in range(n):
            if lab!=F[v][0]: yield 'forest-label',put(x,3,put(F,v,put(F[v],0,lab)))
        # a second root inside the tree that keeps the old label
        yield 'forest-false-root',fin(n,E,TR,put(F,v,(F[v][0],0,e)),N,mat(TR,N))
        yield 'forest-false-root-parent-kept',fin(n,E,TR,put(F,v,(F[v][0],0,F[v][2])),nt,M)
        G2=[(v,f[1],f[2]) if w in sub(v) else f for w,f in enumerate(F)]; G2[v]=(v,0,F[v][2]); yield 'forest-split-parent-kept',fin(n,E,TR,tuple(G2),nt,M)
    rs=[v for v in range(n) if not F[v][1]]
    for r in pick(rs):
        for j in pick(range(e)):                        # root gets a parent: cycle, or components glued
            for dep in (0,1,n-1,n,n+3):
                for lab in {r,*rs[:2]}:
                    G=tuple((lab,f[1]+(0 if w!=r else dep),f[2]) if f[0]==r and w!=r else f for w,f in enumerate(F)); G=put(G,r,(lab,dep,j))
                    N=tuple(i for i in nt if i!=j); yield 'forest-root-with-parent',fin(n,E,TR,G,N,mat(TR,N))
        for s in rs:
            if s!=r:
                for j in pick(range(e+1)):
                    G=tuple((s,f[1]+1,f[2]) if f[0]==r else f for f in F); G=put(G,r,(s,1,j)); yield 'forest-glue',fin(n,E,TR,G,nt,M)
                    G=tuple((s,f[1],f[2]) if f[0]==r else f for f in F); yield 'forest-glue',fin(n,E,TR,G,nt,M)
    # deep forests with depth beyond n (all depths but the root's moved up)
    if any(f[1] for f in F): yield 'forest-depth-big',put(x,3,tuple((f[0],f[1]+n if f[1] else 0,f[2]) for f in F))
    for k in pick(range(len(nt))):
        N=nt[:k]+nt[k+1:]; yield 'nontree-dropped',fin(n,E,TR,F,N,mat(TR,N))
        N=nt[:k]+(nt[k],)+nt[k:]; yield 'nontree-double',fin(n,E,TR,F,N,mat(TR,N))
        for j in pick(range(e+2)):
            N=put(nt,k,j)
            if j!=nt[k]: yield 'nontree-other',fin(n,E,TR,F,N,mat(TR,N))
        yield 'nontree-kind',put(x,4,put(nt,k,NONE))
    if len(nt)>1: N=(nt[1],nt[0])+nt[2:]; yield 'nontree-order',fin(n,E,TR,F,N,mat(TR,N))
    for j in pick(range(e+1)): N=nt+(j,); yield 'nontree-extra',fin(n,E,TR,F,N,mat(TR,N))
    if TR:
        for s in ((1,1,1),(-1,-1,-1),(-1,1,1),(1,-1,-1),(0,-1,1),(1,0,1),(1,-1,0),(0,0,0)): yield 'matrix-sign',fin(n,E,TR,F,nt,mat(TR,nt,s))
        for i in pick(range(len(nt))):
            for t in pick(range(len(TR))):
                for v in (-2,-1,0,1,2):
                    if v!=M[i][t]: Q=[r[:] for r in M]; Q[i][t]=v; yield 'matrix-entry',fin(n,E,TR,F,nt,Q)
        for t in pick(range(len(TR))):
            Q=[r[:t]+r[t+1:] for r in M]; y=fin(n,E,TR[:t]+TR[t+1:],F,nt,Q); yield 'column-dropped',put(y,2,TR)
            Q=[r+[r[t]] for r in M]; y=fin(n,E,TR+(TR[t],),F,nt,Q); yield 'column-extra',put(y,2,TR); yield 'triangle-double',y
            for q in list(permutations(range(3,6)))[1:]:
                TS=put(TR,t,TR[t][:3]+tuple(TR[t][i] for i in q)); yield 'face-permuted',fin(n,E,TS,F,nt,mat(TS,nt))
            for f in (3,4,5):
                for j in pick(range(e+2)):
                    if j!=TR[t][f]: TS=put(TR,t,put(TR[t],f,j)); yield 'face-other',fin(n,E,TS,F,nt,mat(TS,nt))
                TS=put(TR,t,put(TR[t],f,NONE)); yield 'face-kind',fin(n,E,TS,F,nt,mat(TS,nt))
            for q in list(permutations(range(3)))[1:]:
                TS=put(TR,t,tuple(TR[t][i] for i in q)+TR[t][3:]); yield 'triangle-unsorted',fin(n,E,TS,F,nt,mat(TS,nt))
            TS=put(TR,t,TR[t]+(0,)); yield 'triangle-long',put(x,2,TS); yield 'triangle-short',put(x,2,put(TR,t,TR[t][:5]))
        if len(TR)>1: TS=(TR[1],TR[0])+TR[2:]; yield 'triangle-order',fin(n,E,TS,F,nt,mat(TS,nt))
        for t in range(len(TR)-1):                       # a triangle again, not beside itself
            Q=[r+[r[t]] for r in M]; yield 'triangle-double-at-end',fin(n,E,TR+(TR[t],),F,nt,Q)
        t=TR[0]
        for a,b,c in ((t[0],t[0],t[1]),(t[0],t[1],t[1]),(t[0],t[0],t[0])):
            TS=((a,b,c,t[3],t[3],t[3]),)+TR; yield 'triangle-degenerate',fin(n,E,TS,F,nt,mat(TS,nt))
    # edges
    for j in pick(range(e)):
        a,b=E[j]
        yield 'edge-reversed',put(x,1,put(E,j,(b,a))); yield 'edge-long',put(x,1,put(E,j,(a,b,0))); yield 'edge-short',put(x,1,put(E,j,(a,)))
        for y in ((a,a),(b,b),(a,n),(n,n+1),(a,NONE),(NONE,b)): yield 'edge-endpoint',put(x,1,put(E,j,y))
        E2=E[:j+1]+(E[j],)+E[j+1:]; X=build(n,E2,T); yield 'edge-double',X
        E2=E+(E[j],); X=build(n,E2,T); yield 'edge-double-at-end',X
        E2=E[:j]+E[j+1:]                                 # triangles keep a face that is not listed
        J={q:i for i,q in enumerate(E2)}
        TS=tuple((p,q,r)+tuple(J.get(f,g) for f in ((p,q),(p,r),(q,r))) for p,q,r in T for g in (0,)) 
        G=forest(n,E2); tr={f[2] for f in G if f[1]}; N=tuple(i for i in range(len(E2)) if i not in tr)
        yield ('edge-missing' if any(E[j] in ((p,q),(p,r),(q,r)) for p,q,r in T) else 'other-complex'),fin(n,E2,TS,G,N,mat(TS,N))
        TS=tuple((p,q,r)+tuple(J.get(f,len(E2)) for f in ((p,q),(p,r),(q,r))) for p,q,r in T); yield 'edge-missing' if TS and any(len(E2) in t[3:] for t in TS) else 'other-complex',fin(n,E2,TS,G,N,mat(TS,N))
    if e>1: E2=(E[1],E[0])+E[2:]; yield 'edge-order',build(n,E2,T)
    if n:
        E2=E+((n-1,n),); G=F[:-1]+(F[-1],); y=fin(n,E2,TR,tuple((f[0],f[1],e+1 if not f[1] else f[2]) for f in F),nt+(e,),mat(TR,nt+(e,))); yield 'edge-to-unlisted-point',y
        E2=((0,0),)+E; T2=T; J={q:i for i,q in enumerate(E2)}; TS=tuple(t[:3]+tuple(i+1 for i in t[3:]) for t in TR); G=tuple((f[0],f[1],f[2]+1) for f in F); N=(0,)+tuple(i+1 for i in nt)
        yield 'edge-loop',fin(n,E2,TS,G,N,mat(TS,N))
    # number of points against forest rows
    yield 'points-more',put(put(x,0,n+1),8,put(cl,0,cl[0]+1)); yield 'points-more',put(x,0,n+1); yield 'forest-row-extra',put(x,3,F+((n,0,e),)); yield 'forest-row-extra',put(x,3,F+((0,0,e),))
    if n: yield 'points-fewer',put(x,0,n-1); yield 'points-fewer',put(put(x,0,n-1),3,F[:-1])
    for y in (NONE,(),z(n)): yield 'points-kind',put(x,0,y)
    for v in pick(range(n)):
        yield 'forest-row-long',put(x,3,put(F,v,F[v]+(0,))); yield 'forest-row-short',put(x,3,put(F,v,F[v][:2])); 
        for k in range(3): yield 'forest-kind',put(x,3,put(F,v,put(F[v],k,NONE))); yield 'forest-kind',put(x,3,put(F,v,put(F[v],k,())))
        for k in range(3): yield 'forest-kind',put(x,3,put(F,v,put(F[v],k,F[v][k]+1)))
    # steps on the matrix
    r,c=len(nt),len(TR)
    if r and c:
        for p in ((2,-2),(0,),(3,-3)):
            y=fin(n,E,TR,F,nt,M,unit=p); 
            if y[6]: yield 'step-pivot-not-unit',y
            y1=fin(n,E,TR,F,nt,M,unit=(1,-1)+p); 
            if len(y1[6])>len(S): yield 'step-pivot-not-unit',y1
        for k in pick(range(len(S))):
            u,w,X=S[k]; X=unz(X); rr,cc=r-k-1,c-k-1
            for i in pick(range(rr)):
                for j in pick(range(cc)):
                    for d in (1,-1,2):
                        Q=[q[:] for q in X]; Q[i][j]+=d; _,S2,R2,c2=finish(cc,TR,F,nt,Q)
                        yield 'step-entry',x[:6]+(S[:k]+((u,w,zm(Q)),)+S2,R2,(c2[0],c2[1],c2[2],c2[3]))
            _,S2,R2,c2=finish(cc,TR,F,nt,[[0]*cc for _ in range(rr)]); yield 'step-zeroed',x[:6]+(S[:k]+((u,w,zm([[0]*cc for _ in range(rr)])),)+S2,R2,c2)
            for q in ((u+1,w),(u,w+1),(r,w),(u,c),(r-k,w),(u,c-k),(NONE,w),(u,NONE)): yield 'step-index',put(x,6,put(S,k,q+(S[k][2],)))
            yield 'step-long',put(x,6,put(S,k,S[k]+(0,))); yield 'step-short',put(x,6,put(S,k,S[k][:2])); yield 'step-kind',put(x,6,put(S,k,NONE))
            if k+1<len(S): yield 'step-left-out',put(x,6,S[:k]+S[k+1:]) 
            y=x[:6]+(S[:k],R,cl); yield 'steps-fewer',y
        if S:
            u,w,X=S[-1]; yield 'step-twice',put(x,6,S+(S[-1],)); yield 'step-matrix-long',put(x,6,put(S,len(S)-1,(u,w,X+((),)))) ; yield 'step-matrix-long',put(x,6,put(S,len(S)-1,(u,w,tuple(q+(z(0),) for q in X)+(() if X else ((z(0),),)))))
            yield 'step-matrix-kind',put(x,6,put(S,len(S)-1,(u,w,0)))
    # residual
    yield from residual(x0); yield from residual(x)
    for k in range(9):
        for y in (NONE,(),0,z(0),1):
            if x[k]!=y: yield 'member-kind',put(x,k,y)
    yield 'input-long',x+(0,); yield 'input-short',x[:8]
def residual(x):
    r,c=x[7][0],x[7][1]; b0=x[8][0]; s0=len(x[6]); last=x[6][-1][2] if x[6] else x[5]; A=unz(last); R=x[7]
    def give(m,nn,A,D,U,Ui,V,Vi,q=None,name='',B=None):
        d=[D[i][i] for i in range(min(m,nn))]; s=sum(1 for v in d if v)
        q=q or [b//a if a else 0 for a,b in zip(d,d[1:])]; B=B or matmul(U,A,m,m,nn)
        yield name,x[:7]+((m,nn,zm(A),zm(D),zm(U),zm(Ui),zm(V),zm(Vi),zm(B),tuple(map(z,q))),(b0,r-s,c-s,tuple(v for v in d if v>1)))
    Z=lambda m,k:[[0]*k for _ in range(m)]
    U,Ui,V,Vi=(unz(R[i]) for i in (4,5,6,7)); D=unz(R[3]); mn=min(r,c)
    if r and c:
        yield from give(r,c,A,Z(r,c),Z(r,r),Z(r,r),V,Vi,name='residual-U-zero')
        yield from give(r,c,A,Z(r,c),U,Ui,Z(c,c),Z(c,c),name='residual-V-zero')
        for i in range(r):                               # a row of U multiplied: not invertible over the integers
            for f in (0,2,3):
                U2=[[v*(f if k==i else 1) for v in q] for k,q in enumerate(U)]; D2=[[v*(f if k==i else 1) for v in q] for k,q in enumerate(D)]
                yield from give(r,c,A,D2,U2,Ui,V,Vi,name='residual-U-multiplied')
        for j in range(c):
            for f in (0,2):
                V2=[[v*(f if k==j else 1) for k,v in enumerate(q)] for q in V]; D2=[[v*(f if k==j else 1) for k,v in enumerate(q)] for q in D]
                yield from give(r,c,A,D2,U,Ui,V2,Vi,name='residual-V-multiplied')
        for i in range(mn):                              # unimodular, but negative entry
            U2=[[-v if k==i else v for v in q] for k,q in enumerate(U)]; D2=[[-v if k==i else v for v in q] for k,q in enumerate(D)]; U3=[[-v if k==i else v for k,v in enumerate(q)] for q in Ui]
            yield from give(r,c,A,D2,U2,U3,V,Vi,name='residual-D-negative')
        for i in range(mn-1):                            # unimodular, diagonal in another order
            s=list(range(max(r,c))); s[i],s[i+1]=s[i+1],s[i]
            pr=lambda X,m:[X[s[k]] for k in range(m)]; pc=lambda X,m:[[q[s[k]] for k in range(m)] for q in X]
            yield from give(r,c,A,pr(pc(D,c),r),pr(U,r),pc(Ui,r),pc(V,c),pr(Vi,c),name='residual-D-order')
        if r>1:                                          # unimodular, D not diagonal
            U2=[q[:] for q in U]; D2=[q[:] for q in D]; U3=[q[:] for q in Ui]
            U2[1]=[a+b for a,b in zip(U2[1],U2[0])]; D2[1]=[a+b for a,b in zip(D2[1],D2[0])]
            for q in U3: q[0]-=q[1]
            yield from give(r,c,A,D2,U2,U3,V,Vi,name='residual-D-not-diagonal')
        for i in range(mn):                              # D alone altered
            for v in (0,1,2,-1):
                if v!=D[i][i]: D2=[q[:] for q in D]; D2[i][i]=v; yield from give(r,c,A,D2,U,Ui,V,Vi,name='residual-D-altered')
        A2=Z(r,c); q,d=snfcert(A2,r,c); yield 'residual-other-matrix',x[:7]+(q,(b0,r,c,()))
        A2=[[int(i==j) for j in range(c)] for i in range(r)]; q,d=snfcert(A2,r,c); yield 'residual-other-matrix',x[:7]+(q,(b0,r-mn,c-mn,()))
        A2=[[2*v for v in q] for q in A]; q,d=snfcert(A2,r,c); s=sum(1 for v in d if v); yield 'residual-other-matrix',x[:7]+(q,(b0,r-s,c-s,tuple(v for v in d if v>1)))
        # D not diagonal, or diagonal without divisibility: U = V = 1 and D the matrix itself (signs made positive)
        I=eye(r); J=eye(c); neg=[any(v<0 for v in q) and not any(v>0 for v in q) for q in A]; N=[[(-v if neg[i] else v) for v in q] for i,q in enumerate(I)]; N2=matmul(N,A,r,r,c)
        yield from give(r,c,A,N2,N,N,J,J,name='residual-D-is-A')
        if r>1 or c>1:
            for i in range(1,r): p=list(range(r)); p[0],p[i]=i,0; Q=[I[k] for k in p]; yield from give(r,c,A,[A[k] for k in p],Q,Q,J,J,name='residual-D-is-A-permuted')
        for D3 in (Z(r,c),[[int(i==j) for j in range(c)] for i in range(r)],[[2*int(i==j) for j in range(c)] for i in range(r)]):   # B made from the wished D, not from A
            if D3!=D: yield from give(r,c,A,D3,U,Ui,V,Vi,name='residual-B-from-D',B=matmul(D3,Vi,r,c,c))
        for m,k in ((r+1,c),(r,c+1)):                    # a larger matrix that agrees with A where both are defined
            for f in range(min(max(r,c),4)):
                A2=[[A[i][j] if i<r and j<c else int((j if m>r else i)==f) for j in range(k)] for i in range(m)]; q,d=snfcert(A2,m,k); s=sum(1 for v in d[:mn] if v)
                yield 'residual-larger-matrix',x[:7]+(q,(b0,max(r-s,0),max(c-s,0),tuple(v for v in d[:mn] if v>1)))
        B=unz(R[8]); B[0][0]+=1; yield 'residual-B-altered',put(x,7,put(R,8,zm(B)))
    for m,k in ((r+1,c),(r,c+1),(max(r-1,0),c),(r,max(c-1,0)),(r+1,c+1),(0,0)):  # other sizes
        if (m,k)!=(r,c):
            A2=[[A[i][j] if i<r and j<c else 0 for j in range(k)] for i in range(m)]; q,d=snfcert(A2,m,k); s=sum(1 for v in d if v)
            yield 'residual-other-size',x[:7]+(q,(b0,max(m-s,0),max(k-s,0),tuple(v for v in d if v>1)))
            yield 'residual-other-size',x[:7]+(q,(b0,max(r-s,0),max(c-s,0),tuple(v for v in d if v>1)))
    for k in range(10):
        for y in (NONE,(),0,1): 
            if R[k]!=y: yield 'residual-kind',put(x,7,put(R,k,y))
        if type(R[k]) is tuple: yield 'residual-part-long',put(x,7,put(R,k,R[k]+((),))); yield 'residual-part-long',put(x,7,put(R,k,R[k]+(z(0),)))
        if type(R[k]) is tuple and R[k]:
            yield 'residual-part-short',put(x,7,put(R,k,R[k][:-1]))
            if type(R[k][0]) is tuple: yield 'residual-row-long',put(x,7,put(R,k,put(R[k],0,R[k][0]+(z(0),)))); yield 'residual-row-kind',put(x,7,put(R,k,put(R[k],0,0)))
            if type(R[k][0]) is tuple and R[k][0]:
                for y in (NONE,(),0,1,Case('zrow',0,NONE),Case('zrow',1,()),Case('zrow',0,z(0)),Case('homology',0,0)): yield 'residual-entry-kind',put(x,7,put(R,k,put(R[k],0,put(R[k][0],0,y))))
    if R[9]:
        for y in (NONE,z(-1),z(1),z(2),0): yield 'residual-q',put(x,7,put(R,9,(y,)+R[9][1:]))
    yield 'residual-long',put(x,7,R+(0,)); yield 'residual-short',put(x,7,R[:9])
# ---------- blind changes
def places(x,p=()):
    yield p,x
    if type(x) is tuple:
        for i,y in enumerate(x): yield from places(y,p+(i,))
def changes(y):
    if type(y) is int: out=[0,1,2,3,y+1,y+2,NONE,(),z(y)]+([y-1] if y else [])
    elif type(y) is Case: a=iz(y); out=[z(b) for b in (0,1,-1,2,-2,a+1,a-1,-a)]+[a if a>=0 else 0,NONE,(),Case('zrow',0,NONE),Case('homology',0,0)]
    else:
        out=[NONE,0,1,(),y+(0,),y+(z(0),),y+((),)]
        for i in range(min(len(y),5)): out+=[y[:i]+y[i+1:],y[:i]+(y[i],)+y[i:]]
        for i in range(min(len(y)-1,5)): out.append(y[:i]+(y[i+1],y[i])+y[i+2:])
    s=[]; 
    for o in out:
        if not (type(o) is type(y) and o==y) and o not in s: s.append(o)
    return s
def singles(x): return [(p,c) for p,y in places(x) if p for c in changes(y)]
