"""Host-only educational proposer and independent oracle.
The E3 checker imports none of this. Graph integers are exact Python ints.
"""
from collections import deque,Counter
from pathlib import Path
import json

def sign(z):return (max(z,0),max(-z,0))
def dec(x):
    if type(x)is not tuple or len(x)!=2 or any(type(y)is not int or y<0 for y in x) or min(x)!=0:raise ValueError('signed pair')
    return x[0]-x[1]
def graph_root(n,s,t,edges,c):return (n,s,t,tuple((u,v,sign(w))for u,v,w in edges),c)
def inside(x,n):return type(x)is int and 1<=x<=n

def reachable(n,edges,s,rev=False):
    adj=[[]for _ in range(n+1)]
    for i,(u,v,w)in enumerate(edges,1):
        if rev:u,v=v,u
        adj[u].append((v,i))
    found={s};q=deque([s])
    while q:
        u=q.popleft()
        for v,_ in adj[u]:
            if v not in found:found.add(v);q.append(v)
    return found

def bfs(n,edges,s,t,allowed=None):
    adj=[[]for _ in range(n+1)]
    for i,(u,v,w)in enumerate(edges,1):
        if allowed is None or allowed(i,u,v,w):adj[u].append((v,i))
    pred={s:None};q=deque([s])
    while q and t not in pred:
        u=q.popleft()
        for v,i in adj[u]:
            if v not in pred:pred[v]=(u,i);q.append(v)
    assert t in pred,(s,t)
    path=[];u=t
    while u!=s:u,i=pred[u];path.append(i)
    return tuple(reversed(path))

def propose(n,s,t,edges):
    S=reachable(n,edges,s);T=reachable(n,edges,t,True)
    sm=tuple(int(i in S)for i in range(1,n+1));tm=tuple(int(i in T)for i in range(1,n+1))
    if t not in S:return (1,sm)
    R=S&T;dist={s:0};pred={};changed=None
    live=[(i,u,v,w)for i,(u,v,w)in enumerate(edges,1)if u in R and v in R]
    # Standard strict Bellman-Ford relaxations on relevant vertices only.
    for round in range(len(R)):
        changed=None
        for i,u,v,w in live:
            if u in dist and (v not in dist or dist[u]+w<dist[v]):
                dist[v]=dist[u]+w;pred[v]=(u,i);changed=v
        if changed is None:break
    if changed is not None:
        x=changed
        for _ in R:x=pred[x][0]
        c=x;cycle=[]
        while True:
            u,i=pred[x];cycle.append(i);x=u
            if x==c:break
            assert len(cycle)<=len(R)
        cycle=tuple(reversed(cycle));assert sum(edges[i-1][2]for i in cycle)<0,cycle
        return (2,c,bfs(n,edges,s,c),cycle,bfs(n,edges,c,t))
    assert all(i in dist for i in R) and dist[s]==0
    pots=tuple(sign(dist.get(i,0))for i in range(1,n+1))
    path=bfs(n,edges,s,t,lambda i,u,v,w:u in R and v in R and dist[v]==dist[u]+w)
    return (0,sm,tm,pots,path)

# Independent truth oracle for SMALL graphs: all-pairs exact Floyd-Warshall, including parallel min.
def floyd(n,s,t,edges):
    d=[[None]*n for _ in range(n)]
    for i in range(n):d[i][i]=0
    for u,v,w in edges:
        old=d[u-1][v-1]
        if old is None or w<old:d[u-1][v-1]=w
    for k in range(n):
        for i in range(n):
            if d[i][k] is None:continue
            for j in range(n):
                if d[k][j] is None:continue
                x=d[i][k]+d[k][j]
                if d[i][j] is None or x<d[i][j]:d[i][j]=x
    if d[s-1][t-1] is None:return ('no-path',None)
    for k in range(n):
        if d[k][k]<0 and d[s-1][k] is not None and d[k][t-1] is not None:return ('unbounded',None)
    return ('finite',d[s-1][t-1])

# Independent certificate validator: mathematical integer inequalities, explicit input shape.
def direct(root):
    try:
        if type(root)is not tuple or len(root)!=5:raise ValueError('root shape')
        n,s,t,G,c=root
        if type(n)is not int or n<1 or not inside(s,n) or not inside(t,n) or type(G)is not tuple:raise ValueError('graph root')
        edges=[]
        for e in G:
            if type(e)is not tuple or len(e)!=3:raise ValueError('edge shape')
            u,v,w=e
            if not inside(u,n) or not inside(v,n):raise ValueError('edge endpoint')
            edges.append((u,v,dec(w)))
        if type(c)is not tuple or not c or type(c[0])is not int or c[0] not in (0,1,2):raise ValueError('certificate tag')
        def mask(A):
            if type(A)is not tuple or len(A)!=n or any(type(x)is not int or x not in (0,1)for x in A):raise ValueError('mask shape/domain')
            return {i for i,x in enumerate(A,1)if x}
        def walk(ids,a,b,limit,nonempty=False):
            if type(ids)is not tuple or len(ids)>limit or (nonempty and not ids):raise ValueError('walk length/shape')
            end=a;cost=0
            for i in ids:
                if not inside(i,len(edges)):raise ValueError('edge ID')
                u,v,w=edges[i-1]
                if end!=u:raise ValueError('walk discontinuity')
                cost+=w;end=v
            if end!=b:raise ValueError('walk endpoint')
            return cost
        if c[0]==0:
            if len(c)!=5:raise ValueError('finite shape')
            _,a,b,p,path=c;S=mask(a);T=mask(b)
            if type(p)is not tuple or len(p)!=n:raise ValueError('potential length')
            P=[dec(x)for x in p]
            if not {s,t}<=S&T or P[s-1]!=0:raise ValueError('endpoint masks/source potential')
            R=S&T
            for u,v,w in edges:
                if u in S and v not in S:raise ValueError('forward closure')
                if v in T and u not in T:raise ValueError('backward closure')
                if u in R and v in R and P[v-1]>P[u-1]+w:raise ValueError('potential inequality')
            if walk(path,s,t,n-1)!=P[t-1]:raise ValueError('path/potential equality')
            return ('finite',P[t-1]),'accepted'
        if c[0]==1:
            if len(c)!=2:raise ValueError('no-path shape')
            S=mask(c[1])
            if s not in S or t in S:raise ValueError('cut endpoints')
            if any(u in S and v not in S for u,v,w in edges):raise ValueError('forward cut')
            return ('no-path',None),'accepted'
        if len(c)!=5:raise ValueError('unbounded shape')
        _,a,pre,cyc,suf=c
        if not inside(a,n):raise ValueError('cycle anchor')
        walk(pre,s,a,n-1)
        if walk(cyc,a,a,n,True)>=0:raise ValueError('nonnegative cycle')
        walk(suf,a,t,n-1)
        return ('unbounded',None),'accepted'
    except (ValueError,IndexError,TypeError) as ex:return ('refused',None),str(ex)

def claim(root):
    try:
        n,s,t,G,c=root;k=c[0]
        if k==0:return ('finite',dec(c[3][t-1]))
        if k==1:return ('no-path',None)
        if k==2:return ('unbounded',None)
    except (ValueError,IndexError,TypeError):pass
    return None

def ladder(n):
    def w(i):return (i%5)-2
    edges=[]
    for i in range(1,n):
        edges.append((i,i+1,w(i)))
        if i+2<=n:edges.append((i,i+2,w(i)+w(i+1)+1))
    return edges

def ten_graphs():return [
 ('same-vertex',1,1,1,[]),
 ('negative-self',1,1,1,[(1,1,-1)]),
 ('parallel',2,1,2,[(1,2,7),(1,2,2)]),
 ('zero-cycle',3,1,3,[(1,2,0),(2,1,0),(2,3,0)]),
 ('negative-edge',4,1,4,[(1,2,5),(1,3,1),(3,2,-2),(2,4,4),(3,4,10)]),
 ('disconnected',4,1,4,[(1,2,1),(2,2,-1),(3,4,1)]),
 ('cycle-not-reachable',5,1,5,[(1,2,2),(2,5,3),(3,4,-3),(4,3,1),(4,5,0)]),
 ('cycle-cannot-target',5,1,5,[(1,2,1),(2,3,-2),(3,2,0),(1,4,4),(4,5,1)]),
 ('relevant-negative-cycle',4,1,4,[(1,2,1),(2,3,-4),(3,2,1),(3,4,2)]),
 ('ladder8',8,1,8,ladder(8))]

def primary():
    results=[]
    for name,n,s,t,edges in ten_graphs():
        c=propose(n,s,t,edges);root=graph_root(n,s,t,edges,c);truth=floyd(n,s,t,edges)
        assert direct(root)[0]==truth==claim(root),(name,c,truth,direct(root))
        results.append({'name':name,'kind':'positive','root':root,'truth':truth,'expected':truth})
    return results

def scale(n):
    edges=ladder(n);root=graph_root(n,1,n,edges,propose(n,1,n,edges));truth=('finite',sum(i%5-2 for i in range(1,n)))
    # Independent closed rule: each skip is exactly one more than the replaced adjacent chain.
    assert direct(root)[0]==truth==claim(root)
    return {'name':f'ladder-{n}','kind':'scale','n':n,'root':root,'truth':truth,'expected':truth}

def replace_at(obj,path,value):
    if not path:return value
    i,*tail=path;ls=list(obj);ls[i]=replace_at(ls[i],tail,value);return tuple(ls)
def leaves(x,path=()):
    yield path,x
    if type(x)is tuple:
        for i,t in enumerate(x):yield from leaves(t,path+(i,))
def mutations(c,n,m):
    for path,x in leaves(c):
        if type(x)is int:
            for y in sorted(set([0,1,2,x+1,x+2,n+1,m+1])):
                if y!=x:yield replace_at(c,path,y),str(path)+' nat→'+str(y)
        elif type(x)is tuple:
            for y in (x+(0,),x[:-1],x[1:],0,((0,0),)):
                if y!=x:yield replace_at(c,path,y),str(path)+' shape change'

def panel():
    good=primary();by={x['name']:x for x in good};bad=[];used=set();bad_index=0
    def add(source,c,case,edit,root_override=None):
        nonlocal bad_index
        g=by[source];root=g['root'][:4]+(c,) if root_override is None else root_override
        enc=repr(root)
        if enc in used:return False
        if direct(root)[0]!=('refused',None):return False
        used.add(enc);bad_index+=1
        truth=g['truth'];cl=claim(root)
        # For graph malformed controls truth is not defined for altered graph; keep nominal truth unclaimed.
        false=(cl is not None and cl!=truth) if root_override is None else False
        bad.append({'name':f'wrong-{bad_index:03}','kind':'wrong','source':source,'root':root,'truth':truth if root_override is None else None,
                    'expected':('refused',None),'claim':cl if root_override is None else None,'false_claim':false,'class':case,'edit':edit,'reason':direct(root)[1]})
        return True
    # Exactly 140 guaranteed false distance claims, not just corrupted true witnesses.
    for g in good:
        if g['truth'][0]!='finite':continue
        n,s,t,G,c=g['root'];d=g['truth'][1]
        for delta in tuple(range(-10,0))+tuple(range(1,11)):
            p=list(c[3]);p[t-1]=sign(d+delta);assert add(g['name'],c[:3]+(tuple(p),c[4]),'false-distance',f'claim P[t]={d+delta}, truth={d}')
    assert len(bad)==140 and sum(x['false_claim']for x in bad)==140
    # Targeted relevance, parallel IDs, zero, length and cut controls, actual graph unchanged.
    add('cycle-not-reachable',(2,3,(),(3,4),(3,5)),'false-unbounded-unreachable-cycle','negative cycle can reach t, lacks prefix from s')
    add('cycle-cannot-target',(2,2,(1,),(2,3),()),'false-unbounded-no-suffix','negative cycle reachable, lacks suffix to t')
    add('zero-cycle',(2,1,(),(1,2),(1,3)),'false-unbounded-zero-cycle','zero cycle cannot certify negative unboundedness')
    for name in ['parallel','negative-edge','cycle-not-reachable','cycle-cannot-target','ladder8']:
        n,s,t,G,c=by[name]['root'];mask=tuple(int(i==s)for i in range(1,n+1));add(name,(1,mask),'false-no-path','reachable target, nonclosed cut')
    add('negative-self',(0,(1,),(1,),((0,0),),()),'false-finite-on-negative-cycle','empty walk cost0 cannot be optimal when negative return exists')
    n,s,t,G,c=by['parallel']['root'];add('parallel',c[:4]+((1,),),'wrong-parallel-edge','edge ID1 expensive instead of ID2')
    n,s,t,G,c=by['zero-cycle']['root'];add('zero-cycle',c[:4]+((1,2,1,3),),'overlength-finite-walk','zero cycle repeat valid cost but not bounded format')
    n,s,t,G,c=by['cycle-not-reachable']['root'];p=list(c[3]);p[2]=(1,1);add('cycle-not-reachable',c[:3]+(tuple(p),c[4]),'malformed-unused-potential','noncanonical pair at irrelevant vertex3')
    n,s,t,G,c=by['relevant-negative-cycle']['root'];add('relevant-negative-cycle',c[:2]+((),)+c[3:],'missing-prefix','negative relevant truth, no valid supplied prefix');add('relevant-negative-cycle',c[:4]+((),),'missing-suffix','negative relevant truth, no valid supplied suffix');add('relevant-negative-cycle',c[:3]+(c[3]*3,c[4]),'overlength-cycle','negative walk over n bound')
    n,s,t,G,c=by['disconnected']['root'];ms=list(c[1]);ms[1]=0;add('disconnected',(1,tuple(ms)),'broken-forward-cut','edge from source crosses claimed cut')
    # 110 deterministic round-robin distinct certificate edits, all independently refused.
    iters={g['name']:iter(mutations(g['root'][4],g['root'][0],len(g['root'][3])))for g in good};added=0
    while added<110:
        progress=False
        for name,it in list(iters.items()):
            if added>=110:break
            for c,edit in it:
                if add(name,c,'certificate-mutation',edit):added+=1;progress=True;break
            else:del iters[name]
        assert progress
    # Extra malformed graph controls are distinct from wrong-cert counts.
    n,s,t,G,c=by['cycle-not-reachable']['root']
    for i,badroot in enumerate([
        (n,s,t,G+((n+1,t,(0,0)),),c), # late irrelevant edge invalid endpoint
        (n,s,t,G+((3,4,(2,2)),),c), # late irrelevant noncanonical length
        (n,s,t,G+((3,4),),c),
        (n,s,t,G+(((),4,(0,0)),),c),
        (0,s,t,G,c),(n,0,t,G,c),(n,s,n+1,G,c),((n,s,t,G,c,0)),
        (n,s,t,0,c),(n,s,t,G,())]):
        assert add('cycle-not-reachable',c,'malformed-graph',f'whole-input alteration {i+1}',badroot)
    assert len(bad)>=240 and sum(x['false_claim']for x in bad)*2>=len(bad)
    return {'primary':good,'wrong':bad}

# Independent reader froze this graph before our checker: use separate example controls.
def reader_panel():
    G=[(1,2,2),(2,4,3),(1,4,8),(1,2,4),(1,3,1),(3,3,-1)]
    S=(1,1,1,1);T=(1,1,0,1)
    cs=[('reader-finite',1,4,G,(0,S,T,((0,0),(2,0),(0,0),(5,0)),(1,2))),
        ('reader-not-shortest',1,4,G,(0,S,T,((0,0),(4,0),(0,0),(7,0)),(4,2))),
        ('reader-direct-expensive',1,4,G,(0,S,T,((0,0),(2,0),(0,0),(8,0)),(3,))),
        ('reader-same',1,1,G,propose(4,1,1,G)),
        ('reader-unbounded',1,3,G,(2,3,(5,),(6,),())),
        ('reader-return-cycle',1,1,G+[(3,1,0)],(2,3,(5,),(6,),(7,)))]
    out=[]
    for name,s,t,E,c in cs:
        root=graph_root(4,s,t,E,c);truth=floyd(4,s,t,E);expected,reason=direct(root)
        assert expected==truth if 'expensive' not in name and 'not-shortest' not in name else expected==('refused',None)
        out.append({'name':name,'kind':'reader','root':root,'truth':truth,'expected':expected,'reason':reason})
    return out

def freeze():return {**panel(),'reader':reader_panel()}
if __name__=='__main__':print(json.dumps(freeze(),ensure_ascii=False,separators=(',',':')))
