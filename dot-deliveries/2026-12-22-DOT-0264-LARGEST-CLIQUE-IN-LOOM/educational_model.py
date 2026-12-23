"""Desk-only E3 small graph examples. Hard panel cap 17 vertices; not installed Loom.
No network, external solver, repository imports, or native compilation."""
import json, random, pathlib, collections, hashlib, itertools, sys, csv
sys.setrecursionlimit(12000)
D=pathlib.Path(__file__).resolve().parent
NIL=('list',0,())
NONE=('option',0,())
def width(x): return max(1,x.bit_length())
def h(x): return width(x) if isinstance(x,int) else 1
def ordered(a,b): return ('order',0 if a<b else 1 if a==b else 2,())

# A syntax tree builder. Every child receives a new site; let/branch binder
# names determined from the site at which the binder is introduced.
class Def:
    def __init__(self,name,params,body):
        self.name=name; self.sites={}; self.i=0
        self.params=params
        self.root=self.make(body(*[self.local(name+'.'+p) for p in params]))
    def local(self,b): return lambda s:['local',b]
    def make(self,f):
        self.i+=1; s='s'+str(self.i)
        self.sites[s]=f(s); return s
    def result(self):
        return {'parameters':self.params,'sites':self.sites,'root':self.root}
    def lit(self,x): return lambda s:['literal',str(x)]
    def call(self,f,*a): return lambda s:['call',f,[self.make(x) for x in a]]
    def prim(self,p,a,b): return lambda s:['prim',p,[self.make(a),self.make(b)]]
    def get(self,a,b): return lambda s:['get',self.make(a),self.make(b)]
    def length(self,a): return lambda s:['length',self.make(a)]
    def tuple(self,*a): return lambda s:['tuple',[self.make(x) for x in a]]
    def cons(self,a,b): return lambda s:['case','list',1,self.make(self.tuple(a,b))]
    def let(self,a,b): return lambda s:['let',self.make(a),self.make(b(self.local(self.name+'.'+s)))]
    def cases(self,a,name,branches):
        return lambda s:['case_of',self.make(a),name,[[tag,self.make(b(self.local(self.name+'.'+s+'.b'+str(i))))] for i,(tag,b) in enumerate(branches)],None]
    def sel(self,a,b,lt,eq,gt):
        return self.cases(self.prim('compare',a,b),'order',[(0,lambda x:lt),(1,lambda x:eq),(2,lambda x:gt)])
    def lm(self,p,empty,nonempty): return self.cases(p,'list',[(0,lambda x:empty),(1,lambda x:nonempty(self.get(x,self.lit(0)),self.get(x,self.lit(1))))])

def build(pruned,mode='rows'):
    defs={}
    # Each nested body constructed with explicit lexical binder environment.
    def defn(name,params,f):
        class B(Def):
            pass
        d=B.__new__(B)
        Def.__init__(d,name,params,lambda *args:f(d,*args))
        defs[name]=d.result()
    def add(d,a,b): return d.prim('add',a,b)
    def sub(d,a,b): return d.prim('sub',a,b)
    defn('main',['g'],lambda d,g:d.let(d.length(g),lambda n:d.sel(n,d.lit(17),
        d.call('expand',g,d.call('range',n,d.lit('nil')),d.lit(0),d.lit(0)),
        d.call('expand',g,d.call('range',n,d.lit('nil')),d.lit(0),d.lit(0)),d.lit(0))))
    defn('range',['n','p'],lambda d,n,p:d.sel(n,d.lit(0),p,p,
        d.let(sub(d,n,d.lit(1)),lambda k:d.call('range',k,d.cons(k,p)))))
    if mode=='rows':
        defn('edge',['g','u','v'],lambda d,g,u,v:d.get(d.get(g,u),v))
    elif mode=='neighbours':
        defn('edge',['g','u','v'],lambda d,g,u,v:d.let(d.get(g,u),lambda ns:
            d.call('array_scan',ns,d.lit(0),d.length(ns),v)))
        defn('array_scan',['ns','i','n','v'],lambda d,ns,i,n,v:
            d.sel(i,n,d.sel(d.get(ns,i),v,d.call('array_scan',ns,add(d,i,d.lit(1)),n,v),d.lit(1),
                d.call('array_scan',ns,add(d,i,d.lit(1)),n,v)),d.lit(0),d.lit(0)))
    elif mode=='tagged':
        defn('edge',['g','u','v'],lambda d,g,u,v:d.call('list_scan',d.get(g,u),v))
        defn('list_scan',['p','v'],lambda d,p,v:d.lm(p,d.lit(0),lambda u,r:
            d.sel(u,v,d.call('list_scan',r,v),d.lit(1),d.call('list_scan',r,v))))
    else: raise AssertionError(mode)
    defn('filter',['g','u','p'],lambda d,g,u,p:d.lm(p,d.lit('nil'),lambda v,r:
        d.sel(d.call('edge',g,u,v),d.lit(0),d.lit('nil'),
            d.call('filter',g,u,r),d.cons(v,d.call('filter',g,u,r)))))
    defn('max',['a','b'],lambda d,a,b:d.sel(a,b,b,a,a))
    defn('siblings',['g','p','k','best'],lambda d,g,p,k,best:d.lm(p,best,lambda u,r:
        d.let(d.call('expand',g,d.call('filter',g,u,r),add(d,k,d.lit(1)),best),
            lambda better:d.call('siblings',g,r,k,better))))
    if not pruned:
        defn('expand',['g','p','k','best'],lambda d,g,p,k,best:
            d.call('siblings',g,p,k,d.call('max',k,best)))
    else:
        defn('expand',['g','p','k','best'],lambda d,g,p,k,best:d.let(d.call('max',k,best),lambda b:
            d.sel(add(d,k,d.call('colour',g,p,d.lit(0))),b,b,b,d.call('siblings',g,p,k,b))))
        # Check compatibility with already picked vertices of one colour.
        defn('nonadj',['g','u','p'],lambda d,g,u,p:d.lm(p,d.lit(1),lambda v,r:
            d.sel(d.call('edge',g,u,v),d.lit(0),d.lit(0),
                d.call('nonadj',g,u,r),d.lit(0))))
        # Partition in input order into one independent class and remainder.
        # Remainder is accumulated in reverse order; each pass still yields a valid class.
        defn('partition',['g','p','a','r'],lambda d,g,p,a,r:d.lm(p,r,lambda u,t:
            d.sel(d.call('nonadj',g,u,a),d.lit(0),d.lit('nil'),
                d.call('partition',g,t,a,d.cons(u,r)),
                d.call('partition',g,t,d.cons(u,a),r))))
        defn('colour',['g','p','c'],lambda d,g,p,c:d.lm(p,c,lambda u,r:
            d.call('colour',g,d.call('partition',g,p,d.lit('nil'),d.lit('nil')),add(d,c,d.lit(1)))))
    return {'entry':'main','definitions':defs}

def iscase(x):
    return isinstance(x,tuple) and len(x)==3 and isinstance(x[0],str)
def val_type(x):
    return 'natural' if isinstance(x,int) else 'case' if iscase(x) else 'tuple'

class Meter:
    def __init__(self,program,g):
        assert len(g)<=17
        self.prog=program; self.g=g; self.ledger=collections.Counter()
        self.metrics=collections.Counter(); self.depth=0; self.logical_steps=0
        self.literal={'0':0,'1':1,'17':17,'nil':NIL}
    def pay(self,kind,W,C,*q):
        self.ledger[(kind,W,C,*q)]+=1
    def tick(self,defn,site,env,tail,depth):
        self.metrics['site_reaches']+=1
        self.depth=max(self.depth,depth)
        nodes=self.prog['definitions'][defn]['sites']
        node=nodes[site]; tag=node[0]
        def go(s,t=False,e=env): return self.tick(defn,s,e,t,depth)
        if tag=='local':
            self.pay('local.read',1,0); return env[node[1]]
        if tag=='literal':
            self.pay('literal.read',1,0); return self.literal[node[1]]
        if tag=='let':
            v=go(node[1]); e=dict(env); e[defn+'.'+site]=v
            self.metrics['let_extensions']+=1
            return go(node[2],tail,e)
        if tag=='call':
            f=node[1]; a=[go(s) for s in node[2]]
            self.pay('call.ordinary',1,0,len(a))
            self.metrics['call:'+f]+=1
            d=self.prog['definitions'][f]
            if tail and f==defn:
                nd=depth; self.metrics['self_jumps']+=1
            else: nd=depth+1
            return self.tick(f,d['root'],{f+'.'+p:v for p,v in zip(d['parameters'],a)},True,nd)
        if tag=='case_of':
            a=go(node[1]); name=node[2]
            self.metrics['analyses']+=1
            if defn=='expand' and iscase(a) and a[0]=='order' and a[1] in (0,1): self.metrics['prunes']+=1
            if not iscase(a) or a[0]!=name: return NONE
            for i,(j,b) in enumerate(node[3]):
                if j==a[1]:
                    e=dict(env); e[defn+'.'+site+'.b'+str(i)]=a[2]
                    return go(b,tail,e)
            assert node[4] is not None
            return go(node[4],tail)
        if tag=='prim':
            op=node[1]; x,y=[go(s) for s in node[2]]
            assert type(x)==type(y)==int
            a,b=width(x),width(y); m=max(a,b); p=width(2*(a+b+2))
            if op=='add':
                v=x+y; W=a+b+3*(m+1)+4*p; C=width(v); row='add.natural'
            elif op=='sub':
                v=max(0,x-y); W=a+b+a+4*p+2*(m+1); C=width(v); row='sub.natural'
            elif op=='compare':
                v=ordered(x,y); W=a+b+4+4*p+(2*m if a==b else 0); C=2
                row='compare.same-width' if a==b else 'compare.different-width'
            else: raise AssertionError(op)
            self.pay(row,W,C,a,b); return v
        if tag=='get':
            t,i=go(node[1]),go(node[2]); assert val_type(t)=='tuple' and type(i)==int and i<len(t)
            self.pay('get.inside',2+width(i),0,width(i))
            return t[i]
        if tag=='length':
            t=go(node[1]); assert val_type(t)=='tuple'; j=len(t); w=width(j)
            self.pay('length.tuple',1+w,w,w); return j
        if tag=='tuple':
            a=tuple(go(s) for s in node[1]); j=len(a); s=sum(map(h,a))
            self.pay('tuple.form',s+j+1,j+1,j,s); return a
        if tag=='case':
            a=go(node[3]); z=h(a)
            self.pay('case.form',z+2,2,z); return (node[1],node[2],a)
        raise AssertionError(tag)
    def run(self):
        self.pay('top.entry',1,0)
        f=self.prog['entry']; d=self.prog['definitions'][f]
        r=self.tick(f,d['root'],{f+'.g':self.g},True,1)
        return r
    def totals(self):
        return (sum(self.ledger.values()),sum(k[1]*v for k,v in self.ledger.items()),sum(k[2]*v for k,v in self.ledger.items()))

def validate_tree(p):
    for f,d in p['definitions'].items():
        seen=set()
        def visit(s,scope):
            assert s not in seen; seen.add(s); node=d['sites'][s]; t=node[0]
            if t=='local': assert node[1] in scope
            elif t=='literal': assert node[1] in {'0','1','17','nil'}
            elif t=='let':
                visit(node[1],scope); visit(node[2],scope|{f+'.'+s})
            elif t=='case_of':
                visit(node[1],scope); name=node[2]
                assert set(x[0] for x in node[3])==set(range(2 if name=='list' else 3))
                for i,(_,b) in enumerate(node[3]): visit(b,scope|{f+'.'+s+'.b'+str(i)})
            else:
                kids={'call':lambda:node[2],'prim':lambda:node[2],
                      'get':lambda:node[1:],'length':lambda:node[1:],
                      'tuple':lambda:node[1],'case':lambda:[node[3]]}[t]()
                if t=='call': assert len(kids)==len(p['definitions'][node[1]]['parameters'])
                for child in kids: visit(child,scope)
        visit(d['root'],{f+'.'+p for p in d['parameters']}); assert seen==set(d['sites'])

def graph(n,bits):
    edges=list(itertools.combinations(range(n),2)); assert len(bits)==len(edges)
    a=[[0]*n for _ in range(n)]
    for (i,j),b in zip(edges,bits): a[i][j]=a[j][i]=int(b)
    return tuple(map(tuple,a))
def paley(n):
    q={x*x%n for x in range(1,n)}; return tuple(tuple(int((j-i)%n in q) for j in range(n)) for i in range(n))

# independent, deliberately tiny subset count, not a production solver.
def subset_count(a):
    n=len(a); assert n<=17
    c=0; best=0
    for k in range(n+1):
        for s in itertools.combinations(range(n),k):
            if all(a[i][j] for i,j in itertools.combinations(s,2)):
                c+=1; best=k
    return c,best

def pool_graph(g,mode):
    # Intern every distinct value, including unused constants. Empty root may
    # coincide with an empty matrix or row. Values typed by tuple shape.
    pool={}; refs={}
    def intern(v,preferred=None):
        if v in refs: return refs[v]
        if isinstance(v,int): data=v
        elif iscase(v):
            data=['case',v[0],2,v[1],intern(v[2])]
        else: data=['tuple',[intern(x) for x in v]]
        lab=preferred if preferred is not None else 'v'+str(len(pool))
        assert lab not in pool; refs[v]=lab; pool[lab]=data; return lab
    intern(0,'0'); intern(1,'1'); intern(17,'17')
    empty=intern((),'empty'); none=intern(NONE,'none'); intern(NIL,'nil')
    def linked(ns):
        r=NIL
        for x in reversed(ns): r=('list',1,(x,r))
        return r
    if mode=='rows': v=g
    elif mode=='neighbours': v=tuple(tuple(i for i,x in enumerate(row) if x) for row in g)
    elif mode=='tagged': v=tuple(linked(tuple(i for i,x in enumerate(row) if x)) for row in g)
    else: raise AssertionError(mode)
    root=intern(v,'graph')
    return pool,root,[empty,none]

def start(g,p,mode='rows',name='demo'):
    pool,root,built=pool_graph(g,mode)
    return {'batch':'dot-0264','start':name,'context':{'admission':'desk-admission','admission_map':'desk-map',
        'build':'desk-model-only','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},
        'export':'b','program':name,'schedule':'no-external-interruption','scope':'serial-root'},
        'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':{'W':1000000000000,'C':1000000000000},
        'declarations':[['list',2]],'program':p,'selection':['main','entry',1],'builtin_pool':built}

def enc(x): return (json.dumps(x,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def rep_edge_cost(g,u,v,mode):
    # Pure row-membership cost as an isolated three-parameter call, including
    # call and three fresh argument reads (4 W), but no top entry.
    def cmp(a,b):
        wa,wb=width(a),width(b)
        return wa+wb+4+4*width(2*(wa+wb+2))+(2*wa if wa==wb else 0)
    if mode=='rows': return 4+3+(2+width(u))+(2+width(v)),0
    # Straight scan every neighbour until found (no early order exit).
    # Explicit pseudocode in report; counts row Get, length, comparison,
    # inner Get, comparison, successor and recursion.
    ns=[i for i,e in enumerate(g[u]) if e]; W=4+2+2+width(u); C=0
    if mode=='neighbours':
        # length once, then scan(ns,i=0,n,v) call (4 reads + call).
        j=len(ns); W+=1+width(j)+5; C+=width(j); i=0
        while True:
            W+=2+cmp(i,j); C+=2
            if i==j: W+=1; break
            W+=2+2+width(i)+1+cmp(ns[i],v); C+=2
            if ns[i]==v: W+=1; break
            wi=width(i); m=max(wi,1); W+=2+wi+1+3*(m+1)+4*width(2*(wi+3))
            i+=1; C+=width(i); W+=4 # read ns,n,v and call
    else:
        # scan(list,v) call; list analysis is structural, pair slots Get.
        W+=2
        for j,x in enumerate(ns):
            W+=1+2+3+1+cmp(x,v); C+=2
            if x==v: W+=1; break
            W+=2+3+1+1 # tail Get, v, call
        else: W+=1+1
    return W,C

def main():
    ps=[build(False),build(True)]; [validate_tree(p) for p in ps]
    for mode,p in zip(('raw','colour'),ps):
        doc=start(paley(13),p,name='paley13-'+mode)
        (D/('paley13-'+mode+'.json')).write_bytes(enc(doc))
    with (D/'model-runs.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['graph','n','edges','oracle_cliques','oracle_max','arm','answer','visits','edge_looks','prunes','paid_events','W','C','site_reaches','analyses','let_extensions','self_jumps','max_open_activations'])
        counts=collections.Counter()
        def test(name,g):
            n=len(g); c,b=subset_count(g); e=sum(sum(x) for x in g)//2
            for arm,p in zip(('raw','colour'),ps):
                m=Meter(p,g); result=m.run(); total=m.totals()
                visits=m.metrics['call:expand']; looks=m.metrics['call:edge']
                assert result==b and (visits==c if arm=='raw' else visits<=c),(name,result,b,visits,c)
                if arm=='raw':
                    X=visits-1; L=looks; S=X-n; Q=visits
                    byrow=collections.Counter()
                    for k,v in m.ledger.items(): byrow[k[0]]+=v
                    assert byrow['call.ordinary']==n+1+3*Q+2*X+2*L
                    assert byrow['literal.read']==5+2*n+5*X+3*L+S
                    assert byrow['local.read']==6+5*n+10*Q+12*X+10*L+S
                    assert byrow['get.inside']==4*L+3*X+S
                    assert byrow['compare.same-width']+byrow['compare.different-width']==n+Q+L+2
                    assert byrow['tuple.form']==byrow['case.form']==X
                    assert byrow['sub.natural']==n and byrow['add.natural']==X
                    assert byrow['length.tuple']==byrow['top.entry']==1
                w.writerow([name,n,e,c,b,arm,result,visits,looks,m.metrics['prunes'],*total,
                    m.metrics['site_reaches'],m.metrics['analyses'],m.metrics['let_extensions'],m.metrics['self_jumps'],m.depth])
                counts[arm]+=1
                if name.startswith('paley'):
                    rows=[{'row':k[0],'W':k[1],'C':k[2],'parameters':list(k[3:]),'count':v} for k,v in sorted(m.ledger.items())]
                    (D/(name+'-'+arm+'-tariffs.json')).write_bytes(enc(rows))
            f.flush()
        for n in range(6):
            for x in range(1<<(n*(n-1)//2)):
                test('all-'+str(n)+'-'+str(x),graph(n,[(x>>i)&1 for i in range(n*(n-1)//2)]))
        rnd=random.Random(264)
        for i in range(200):
            n=rnd.randrange(1,11); test('random-'+str(i),graph(n,[rnd.randrange(2) for _ in range(n*(n-1)//2)]))
        for n in (5,13,17): test('paley-'+str(n),paley(n))
    with (D/'representation.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['graph','mode','input_section_bytes','complete_raw_start_bytes','look_W_min','look_W_sum','look_W_max','look_C_sum','ordered_look_count'])
        for n in (5,13,17):
            g=paley(n)
            for mode in ('rows','neighbours','tagged'):
                program=build(False,mode); validate_tree(program)
                doc=start(g,program,mode,name='comparison')
                section={k:doc[k] for k in ('pool','admissions','offered','builtin_pool','declarations')}
                def linked(ns):
                    r=NIL
                    for x in reversed(ns): r=('list',1,(x,r))
                    return r
                view=g if mode=='rows' else tuple(tuple(i for i,x in enumerate(row) if x) for row in g)
                if mode=='tagged': view=tuple(linked(row) for row in view)
                costs=[]
                for u in range(n):
                    for v in range(n):
                        m=Meter(program,g); node=program['definitions']['edge']
                        # Three obtained caller argument reads plus ordinary call.
                        m.pay('local.read',1,0); m.pay('local.read',1,0); m.pay('local.read',1,0)
                        m.pay('call.ordinary',1,0,3)
                        ans=m.tick('edge',node['root'],{'edge.g':view,'edge.u':u,'edge.v':v},True,1)
                        assert ans==g[u][v]
                        E,W,C=m.totals(); costs.append((W,C))
                        assert (W,C)==rep_edge_cost(g,u,v,mode),(mode,u,v,W,C,rep_edge_cost(g,u,v,mode))
                w.writerow(['paley-'+str(n),mode,len(enc(section)),len(enc(doc)),
                    min(x[0] for x in costs),sum(x[0] for x in costs),max(x[0] for x in costs),sum(x[1] for x in costs),len(costs)])
    print('PASS desk results; each arm',dict(counts),'panel cap=17; native NOT RUN')
if __name__=='__main__': main()
