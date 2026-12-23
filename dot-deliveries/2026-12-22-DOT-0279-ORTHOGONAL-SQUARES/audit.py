"""Independent row-by-row mate oracle and resolved-source tariff audit (not runtime)."""
from pathlib import Path
from itertools import permutations,product
from collections import Counter
import json
import model
D=Path(__file__).parent
def valid(g):
    n=len(g);s=set(range(n))
    return n>0 and all(len(r)==n and set(r)==s for r in g) and all({g[r][c] for r in range(n)}==s for c in range(n))
def oracle(g,cap):
    n=len(g);ps=list(permutations(range(n)));m=[tuple(range(n))];cols=[{c} for c in range(n)]
    pairs={(g[0][c],c) for c in range(n)};tries=0
    def rec(r):
        nonlocal tries
        if r==n:return tuple(m)
        for p in ps:
            tries+=1
            if tries>cap:raise RuntimeError('CAPPED independent row attempts')
            if any(p[c] in cols[c] or (g[r][c],p[c]) in pairs for c in range(n)):continue
            m.append(p)
            for c in range(n):cols[c].add(p[c]);pairs.add((g[r][c],p[c]))
            ret=rec(r+1)
            if ret is not None:return ret
            for c in range(n):cols[c].remove(p[c]);pairs.remove((g[r][c],p[c]))
            m.pop()
        return None
    return rec(1),tries

def cell_count(n,lim):
    # Chronological cell generation, unlike whole-row permutation generation.
    # The direct masks are mathematical booleans, no large computation or mates.
    a=[list(range(n))]+[[r]+[-1]*(n-1) for r in range(1,n)]
    col=[set(range(n))]+[{c} for c in range(1,n)]
    row=[set(range(n))]+[{r} for r in range(1,n)]
    loc=[(r,c) for r in range(1,n) for c in range(1,n)];tries=0;words=[]
    def rec(k):
        nonlocal tries
        if k==len(loc):
            words.append(''.join(str(x) for rr in a for x in rr));return
        r,c=loc[k]
        for x in range(n):
            tries+=1
            if tries>lim:raise RuntimeError('CAPPED independent cell count')
            if x in row[r] or x in col[c]:continue
            a[r][c]=x;row[r].add(x);col[c].add(x);rec(k+1);row[r].remove(x);col[c].remove(x);a[r][c]=-1
    rec(0)
    return words,tries

def expand_pool(doc):
    pool=doc['pool'];seen={}
    def un(k,st=()):
        assert k in pool and k not in st
        if k in seen:return seen[k]
        a=pool[k]
        if type(a)==int:v=a
        elif a[0]=='tuple':v=tuple(un(x,st+(k,)) for x in a[1])
        elif a[0]=='case':
            assert a[2]==dict([('option',2),('truth',2),('order',3)]+doc['declarations'])[a[1]] and 0<=a[3]<a[2]
            v=('tag',a[1],a[3],un(a[4],st+(k,)))
        else:raise AssertionError(a)
        seen[k]=v;return v
    for k in pool:un(k)
    assert len(set(seen.values()))==len(seen)
    return seen
def static(doc):
    defs=doc['program']['definitions'];pool=expand_pool(doc);choices=dict(doc['declarations']+[('option',2),('truth',2),('order',3)])
    assert len(defs['main']['parameters'])==1
    total=0
    for f,df in defs.items():
        seen=set();sites=df['sites'];pp=df['parameters'];assert len(set(pp))==len(pp) and not set(sites)&set(pp)
        def inspect(k,env):
            assert k in sites and k not in seen and k!='entry';seen.add(k);a=sites[k];o=a[0]
            if o=='literal':assert a[1] in pool;return
            if o=='local':assert a[1] in env;return
            if o=='let':
                inspect(a[1],env);inspect(a[2],env|{f+'.'+k});return
            if o=='case_of':
                inspect(a[1],env);assert a[4] is None and sorted(j for j,b in a[3])==list(range(choices[a[2]]))
                for i,(j,b) in enumerate(a[3]):inspect(b,env|{f+'.'+k+'.b'+str(i)})
                return
            if o=='call':assert a[1] in defs and len(a[2])==len(defs[a[1]]['parameters'])>0;children=a[2]
            elif o=='tuple':children=a[1]
            elif o=='case':assert 0<=a[2]<choices[a[1]];children=[a[3]]
            elif o=='length':children=[a[1]]
            elif o=='get':children=a[1:]
            elif o=='prim':assert a[1] in {'add','sub','compare'} and len(a[2])==2;children=a[2]
            else:raise AssertionError(o)
            if o in ('length','get','prim'):
                for s in children:
                    while sites[s][0]=='let':s=sites[s][2]
                    assert sites[s][0]!='case_of','B14'
            for s in children:inspect(s,env)
        inspect(df['root'],{f+'.'+x for x in pp});assert seen==set(sites);total+=len(seen)
    return total,pool

def b(x):return len(bin(x))-2
def h(v):return b(v) if type(v)==int else 1
class Audit:
    def __init__(self,doc,limit):
        self.doc=doc;self.limit=limit;self.total=[0,0,0,0,0];self.count=Counter();self.defs=doc['program']['definitions'];self.sites,self.pool=static(doc)
    def charge(self,r,w,c):
        self.count[r]+=1;self.total[0]+=w;self.total[1]+=c;self.total[2]+=1
        if self.total[2]>self.limit:raise RuntimeError('CAPPED independent paid')
    def f(self,f,values):
        df=self.defs[f];bind=dict(zip([f+'.'+x for x in df['parameters']],values));return self.e(f,df['root'],bind)
    def e(self,f,k,env):
        a=self.defs[f]['sites'][k];o=a[0]
        def e(j):return self.e(f,j,env)
        if o=='local':self.charge('local.read',1,0);return env[a[1]]
        if o=='literal':self.charge('literal.read',1,0);return self.pool[a[1]]
        if o=='let':
            v=e(a[1]);self.total[3]+=1;return self.e(f,a[2],env|{f+'.'+k:v})
        if o=='case_of':
            v=e(a[1]);assert v[0]=='tag' and v[1]==a[2]
            self.total[4]+=1
            i,body=next((i,x[1]) for i,x in enumerate(a[3]) if x[0]==v[2])
            return self.e(f,body,env|{f+'.'+k+'.b'+str(i):v[3]})
        if o=='call':
            v=[e(x) for x in a[2]];self.charge('call.ordinary',1,0);return self.f(a[1],v)
        if o=='tuple':
            v=tuple(e(x) for x in a[1]);j=len(v)+1;self.charge('tuple.form',j+sum(h(x) for x in v),j);return v
        if o=='case':
            v=e(a[3]);self.charge('case.form',2+h(v),2);return ('tag',a[1],a[2],v)
        if o=='length':
            v=e(a[1]);assert isinstance(v,tuple);w=b(len(v));self.charge('length.tuple',1+w,w);return len(v)
        if o=='get':
            v,i=e(a[1]),e(a[2]);assert 0<=i<len(v);self.charge('get.inside',b(i)+2,0);return v[i]
        if o=='prim':
            x,y=[e(z) for z in a[2]];u,v=b(x),b(y);q=max(u,v)+1;t=4*b(2*(u+v+2))
            if a[1]=='add':r=x+y;self.charge('add.natural',u+v+q+t+2*q,b(r));return r
            if a[1]=='sub':r=max(x-y,0);self.charge('sub.natural',u+v+u+t+2*q,b(r));return r
            self.charge('compare.same-width' if u==v else 'compare.different-width',u+v+3+t+1+(2*(q-1) if u==v else 0),2)
            return ('tag','order',int(x>=y)+int(x>y),())
        raise AssertionError(a)
    def run(self):
        self.charge('top.entry',1,0);return self.f('main',[self.pool[self.doc['admissions']['input']]])
def mate_from_wire(g,v):
    n=len(g);ans=v[3];out=[[-1]*n for _ in range(n)]
    for k in range(n-1,-1,-1):
        assert ans[0:3]==('tag','list',1);ps,ans=ans[3]
        for r in range(n-1,-1,-1):
            assert ps[0:3]==('tag','list',1);pair,ps=ps[3]
            c,a=pair;assert g[r][c]==a and out[r][c]==-1;out[r][c]=k
        assert ps==('tag','list',0,())
    assert ans==('tag','list',0,())
    return out

def main():
    rows=[json.loads(x) for x in (D/'RUNS.jsonl').read_text().splitlines()];tries=paid=0;counts=Counter()
    for rec in rows:
        g=tuple(tuple(r) for r in rec['L']);assert valid(g)
        m,t=oracle(g,2000000-tries);tries+=t
        assert (m is not None)==(rec['answer']==2)
        if m is not None:assert model.direct_valid(g,m)
        doc,_=model.compileP(g);a=Audit(doc,30000000-paid);ans=a.run();paid+=a.total[2]
        assert ans[:3]==('tag','answer',rec['answer'])
        if rec['answer']==2:
            assert mate_from_wire(g,ans)==rec['mate']
            mt=rec['mate']; assert valid(mt)
            assert len({(g[i][j],mt[i][j]) for i in range(len(g)) for j in range(len(g))})==len(g)**2
        assert a.total==[rec[k] for k in ('W','C','paid','lets','analyses')],(rec['n'],rec['index'])
        assert a.count==rec['rows'];assert rec['logical_lines']==a.total[2]+a.total[3]+2*a.total[4]+1
        counts[rec['n']]+=1
    print('independent row oracle and resolved tree price audit PASS',dict(counts),'row attempts',tries,'paid',paid,'sites',a.sites,flush=True)
    for n in (3,4,5):
        ws,ct=cell_count(n,5000000)
        expected=[''.join(str(x) for rr in r['L'] for x in rr) for r in rows if r['n']==n]
        assert ws==expected
        print('independent reduced small catalogue PASS',n,len(ws),ct,flush=True)
    words=[x for p in sorted(D.glob('REDUCED6-*.txt')) for x in p.read_text().splitlines()]
    assert len(words)==len(set(words))==9408 and words==sorted(words)
    for w in words:
        assert len(w)==36 and w[:6]=='012345' and w[::6]=='012345'
        assert valid(tuple(tuple(map(int,w[r:r+6])) for r in range(0,36,6)))
    print('n6 catalogue shape order uniqueness PASS',len(words),flush=True)
    try:
        ws,ct=cell_count(6,5000000)
        assert ws==words
        print('independent cell-by-cell generation full n6 equality PASS',len(ws),'attempts',ct,flush=True)
    except RuntimeError as ex:
        print(str(ex),flush=True)
    for p in D.glob('START-*.json'):
        if 'ANSWERS' in p.name:continue
        doc=json.loads(p.read_text());a=Audit(doc,30000000);ans=a.run()
        assert a.total[:2]==[doc['grant']['W'],doc['grant']['C']]
        assert ans[0]=='tag' and ans[1]=='answer' and ans[2]==(2 if 'with-mate' in p.name else 1)
        print(p.name,'static and exact grant PASS',a.sites,a.total,flush=True)
if __name__=='__main__':main()
