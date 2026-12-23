"""Finite group constructions, proof data, independent oracle and exact desk price."""
import itertools,json,pathlib,sys,copy
from collections import Counter,deque
from group_checker import *
P=pathlib.Path
def table(elements,mul):
    idx={x:i for i,x in enumerate(elements)}
    return [[idx[mul(a,b)] for b in elements] for a in elements]
def cyc(n):return [[(i+j)%n for j in range(n)] for i in range(n)]
def product(A,B):return table(list(itertools.product(range(len(A)),range(len(B)))),lambda a,b:(A[a[0]][b[0]],B[a[1]][b[1]]))
def semi(m,h):return table(list(itertools.product(range(m),range(h))),lambda a,b:((a[0]+(-1)**a[1]*b[0])%m,(a[1]+b[1])%h))
def quat():return table(list(itertools.product(range(4),range(2))),lambda a,b:((a[0]+(-1)**a[1]*b[0]+2*a[1]*b[1])%4,(a[1]+b[1])%2))
def a4():
    act=(0,2,3,1)
    def apply(x,k):
        for _ in range(k):x=act[x]
        return x
    return table(list(itertools.product(range(4),range(3))),lambda a,b:(a[0]^apply(b[0],a[1]),(a[1]+b[1])%3))
def valid(T):
    n=len(T)
    return bool(n) and all(len(r)==n and all(type(x)==int and 0<=x<n for x in r) for r in T) and all(T[0][i]==i==T[i][0] and any(T[i][j]==0==T[j][i] for j in range(n)) for i in range(n)) and all(T[T[i][j]][k]==T[i][T[j][k]] for i,j,k in itertools.product(range(n),repeat=3))
def orders(T):
    n=len(T);out=[]
    for x in range(n):
        p=0
        for k in range(1,n+1):
            p=T[p][x]
            if p==0:out.append(k);break
        else:raise AssertionError('not group')
    return dict(sorted(Counter(out).items()))
def words(T):
    n=len(T);g=[]
    while True:
        out=[[0,0,0]];seen={0}
        for i,(x,_,_) in enumerate(out):
            for j,y in enumerate(g):
                p=T[x][y]
                if p not in seen:seen.add(p);out.append([p,i,j])
        if len(seen)==n:return g,out
        g.append(min(set(range(n))-seen))
def group(T):
    n=len(T)
    return [T,[next(j for j in range(n) if T[i][j]==0==T[j][i]) for i in range(n)],*words(T)]
def corpus():
    G={f'C{n}':cyc(n) for n in range(1,13)}
    G.update(V4=product(cyc(2),cyc(2)),S3=semi(3,2),C4xC2=product(cyc(4),cyc(2)),C2cubed=product(cyc(2),product(cyc(2),cyc(2))),D8=semi(4,2),Q8=quat(),C3xC3=product(cyc(3),cyc(3)),D10=semi(5,2),C6xC2=product(cyc(6),cyc(2)),D12=semi(6,2),A4=a4(),Dic3=semi(3,4),C4xC4=product(cyc(4),cyc(4)),Q8xC2=product(quat(),cyc(2)))
    assert all(valid(T) for T in G.values())
    return {k:group(T) for k,T in G.items()}
def relabel(T):
    n=len(T);p=[0]+list(reversed(range(1,n)));U=[[0]*n for _ in range(n)]
    for i,j in itertools.product(range(n),repeat=2):U[p[i]][p[j]]=p[T[i][j]]
    return group(U),p
def loop10():
    # Steiner loop on affine plane of 9 points over F3, plus identity.
    def op(a,b):
        if a==0:return b
        if b==0:return a
        if a==b:return 0
        x,y=divmod(a-1,3);u,v=divmod(b-1,3)
        return 1+((-x-u)%3)*3+((-y-v)%3)
    return [[op(a,b) for b in range(10)] for a in range(10)]
def make():
    G=corpus();rows=[]
    def row(id,A,B,mode,claim,want,kind,mutation=None):
        rows.append(dict(id=id,A=A,B=B,mode=mode,claim=claim,want=want,kind=kind,mutation=mutation))
    for name,g in list(G.items()):
        if len(g[0])>12:continue
        rel,p=relabel(g[0]);G[name+'-r']=rel
        for mode in (0,1):row(name+'-iso-'+str(mode),name,name+'-r',mode,[0,p],'iso','positive')
    orig=[k for k in G if not k.endswith('-r') and len(G[k][0])<=12]
    for a,b in itertools.combinations(orig,2):
        if len(G[a][0])!=len(G[b][0]):continue
        oa,ob=orders(G[a][0]),orders(G[b][0]);k=next((x for x in range(1,len(G[a][0])+1) if oa.get(x,0)!=ob.get(x,0)),None)
        assert k is not None,(a,b)
        for mode in (0,1):row(a+'--'+b+'-'+str(mode),a,b,mode,[1,[k,oa.get(k,0),ob.get(k,0)]],'noniso','negative')
    assert orders(G['C4xC4'][0])==orders(G['Q8xC2'][0])
    row('collision16','C4xC4','Q8xC2',1,[1,[2,3,3]],'refused','collision')
    # 132 table-cell changes over C4,C5,C6; distinct, one coordinate each.
    c=0
    for a in ('C4','C5','C6'):
        n=len(G[a][0])
        for i,j in itertools.product(range(n),repeat=2):
            for v in range(n):
                if v==G[a][0][i][j]:continue
                row('cell-'+str(c),a,a,1,[0,list(range(n))],'refused','mutated-table',['cell',i,j,v]);c+=1
                if c==132:break
            if c==132:break
        if c==132:break
    # 100 single-map-image changes of genuine identity map.
    c=0
    for a in ('C4','C5','C6','C7'):
        n=len(G[a][0])
        for i,j in itertools.product(range(n),repeat=2):
            if i==j:continue
            m=list(range(n));m[i]=j
            row('map-'+str(c),a,a,1,[0,m],'refused','mutated-map');c+=1
            if c==100:break
        if c==100:break
    for k in range(1,5):
        row('count-'+str(k),'C4','V4',1,[1,[k,orders(G['C4'][0]).get(k,0)+1,orders(G['V4'][0]).get(k,0)]],'refused','mutated-count')
    # explicitly malformed whole table substitutions; not one-cell mutations.
    L=loop10();assert not valid(L) and all(len(set(r))==10 for r in L) and all(len({L[i][j] for i in range(10)})==10 for j in range(10))
    G['loop10']=[L,list(range(10)),[1,2,5],[[0,0,0]]]
    U=[[(i-j)%5 for j in range(5)] for i in range(5)];assert not valid(U)
    G['quasi5']=[U,list(range(5)),[],[[0,0,0]]]
    row('loop10','loop10','C10',0,[0,list(range(10))],'refused','nongroup')
    row('quasi5','quasi5','C5',0,[0,list(range(5))],'refused','nongroup')
    # additional nonassoc loop with valid inverse and generated words independent of associativity.
    g,w=words(L);G['loop10'][2:]=[g,w]
    row('loop10-gen','loop10','C10',1,[0,list(range(10))],'refused','nongroup')
    return G,rows
def tu(x):return tuple(map(tu,x)) if isinstance(x,list) else x
def payload(G,r):
    A=copy.deepcopy(G[r['A']]);B=G[r['B']]
    if r['mutation']:
        _,i,j,x=r['mutation'];A[0][i][j]=x
    tag,c=r['claim'];return (tu(A),tu(B),r['mode'],Case('claim',tag,tu(c)))
def main():
    G,rs=make()
    P('GROUPS.json').write_text(json.dumps(G,separators=(',',':'))+'\n')
    P('DATA.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rs))
    P('PROGRAM.json').write_text(json.dumps(bc.PROGRAM,separators=(',',':'))+'\n')
    for r in rs:
        obj=payload(G,r);doc=document(obj,r['id']);m=Model(doc)
        try:v=verdict(m.run());st='complete'
        except (RuntimeError,RecursionError,AssertionError) as e:v=None;st='NOT RUN '+str(e)
        line=dict(id=r['id'],mode=r['mode'],n=len(G[r['A']][0]),kind=r['kind'],result=v,want=r['want'],status=st,W=m.w,C=m.c,E=m.count,match=st=='complete' and v==r['want'])
        with P('MODEL.jsonl').open('a') as f:f.write(json.dumps(line,separators=(',',':'))+'\n')
        if not line['match']:print(line,flush=True)
    print(Counter(r['kind'] for r in rs),flush=True)
if __name__=='__main__':main()
