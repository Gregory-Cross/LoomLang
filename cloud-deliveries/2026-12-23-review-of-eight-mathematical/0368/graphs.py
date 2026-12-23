"""Every guard of every delivered graph, read symbolically and compared with equations derived anew from the paper table."""
from lib import *
from fractions import Fraction
def rank(rows):
    rows=[[Fraction(x) for x in r] for r in rows]; r=0
    for c in range(len(rows[0]) if rows else 0):
        p=next((i for i in range(r,len(rows)) if rows[i][c]),None)
        if p is None: continue
        rows[r],rows[p]=rows[p],rows[r]
        for i in range(r+1,len(rows)):
            if rows[i][c]:
                t=rows[i][c]/rows[r][c]; rows[i]=[a-t*b for a,b in zip(rows[i],rows[r])]
        r+=1
    return r
def check(f,g):
    G=guards(g); den,basis,rows,base,norm=expected(f); q=f[2]; L=3+2*len(den)+2*len(basis)+(2*(q+1) if norm else 0)
    want=[('len',L)]+[('self',i) for i in range(L)]+[('fix',0,IDX[f[0]]),('fix',1,base[0]),('fix',2,base[1])]
    n=len(den)+len(basis)+(q+1 if norm else 0)
    def unit(i,c): w=[0]*n; w[i]=c; return w
    want+=[('eq',unit(i,1),v) for i,(_,v) in enumerate(den)]+[('eq',[0]*len(den)+w+[0]*(n-len(den)-len(w)),r) for w,r in rows]
    if norm: b=len(den)+len(basis); want+=[('eq',unit(b,1),1)]+[('eq',unit(b+j,j),0) for j in range(1,q+1)]
    got=[]
    for s,a,b in G:
        if 'len' in a[0]: got.append(('len',b[1]) if a==({'len':1},0) and not b[0] else '?'); continue
        if a==b and len(a[0])==1 and a[1]==0: got.append(('self',*a[0])); continue
        if a[1]==0 and len(a[0])==1 and not b[0] and list(a[0])[0]<3: got.append(('fix',*a[0],b[1])); continue
        w=[]
        for i in range(n):
            p,m=3+2*i,4+2*i; x=a[0].get(p,0)-b[0].get(p,0); y=a[0].get(m,0)-b[0].get(m,0); assert x==-y; w.append(x)
        got.append(('eq',w,b[1]-a[1]))
    S=g['definitions']['main']['sites']; E=len(want)-1-L-3
    s=sum(sum(map(abs,w[1])) for w in want if w[0]=='eq')
    return got==want,len(G),len(rows),rank([w for w,_ in rows]),len(basis),(len(S),22+9*L+5*E+4*s)
if __name__=='__main__':
    ok=0
    for f in FAM+PRICE:
        r=check(f,graph(f)); print(*f,'guards as derived:',r[0],'| guards',r[1],'rows',r[2],'rank',r[3],'unknown numerators',r[4],'| sites, formula',r[5]); ok+=r[0] and r[3]==r[4] and r[5][0]==r[5][1]
    print('graphs fully right:',ok,'of 12')
    # planted fault: change one literal of a residual row, one operand
    import copy
    g=graph(FAM[0]); bad=0; tried=0
    S=g['definitions']['main']['sites']
    for k,e in S.items():
        if e[0]=='literal' and e[1] in('n1','n2','n10'):
            h=copy.deepcopy(g); h['definitions']['main']['sites'][k]=['literal','n3']; tried+=1
            try: bad+=check(FAM[0],h)[0]
            except AssertionError: pass
    print('planted literal faults',tried,'unseen',bad)
