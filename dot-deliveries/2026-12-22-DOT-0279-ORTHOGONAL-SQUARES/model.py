"""Ordinary fully-funded E3 value-and-invoice paper model for 0279. No runtime imports."""
from dataclasses import dataclass
from pathlib import Path
from collections import Counter
from itertools import permutations
import json,sys,time
D=Path(__file__).parent
sys.setrecursionlimit(10000)

@dataclass(frozen=True)
class Case:
    name:str
    j:int
    v:object
EPS=()
NIL=Case('list',0,EPS)
FALSE=Case('truth',0,EPS)
TRUE=Case('truth',1,EPS)
NONE=Case('option',0,EPS)
INVALID=Case('answer',0,EPS)
CLOSED=Case('answer',1,EPS)
def cons(v,t): return Case('list',1,(v,t))
def tolist(v):
    a=[]
    while v.j==1: a.append(v.v[0]);v=v.v[1]
    assert v==NIL
    return a

# Symbolic syntax; each use expands to a fresh written occurrence.
def V(x): return ('v',x)
def L(x): return ('lit',x)
def call(f,*a): return ('call',f,a)
def let(x,v,b): return ('let',x,v,b)
def tup(*a): return ('tuple',a)
def tag(c,j,p): return ('tag',c,j,p)
def ca(x,c,*bs): return ('case',x,c,bs)
def get(t,i):return ('get',t,i)
def length(t):return ('length',t)
def prim(op,a,b):return ('prim',op,a,b)
def add(a,b):return prim('add',a,b)
def sub(a,b):return prim('sub',a,b)
def cmp(a,b):return prim('compare',a,b)
def inc(x):return add(x,L(1))
def dec(x):return sub(x,L(1))
def eq(a,b,y,n):return ca(cmp(a,b),'order',(0,'z0',n),(1,'z1',y),(2,'z2',n))
def lt(a,b,y,n):return ca(cmp(a,b),'order',(0,'z0',y),(1,'z1',n),(2,'z2',n))
def cond(a,y,n):return ca(a,'truth',(0,'zz0',n),(1,'zz1',y))
def listcase(a,nil,bind,body):return ca(a,'list',(0,'zz0',nil),(1,bind,body))
def consE(x,t):return tag('list',1,tup(x,t))
def head(x):return get(x,L(0))
def tail(x):return get(x,L(1))
def cell(g,r,c):return get(get(g,r),c)

P={}
def fn(name,args,body):P[name]=(args.split(),body)
# Input domain: tuple of tuples of naturals. Validate Latin conditions.
gs=call('groups',V('g'),V('n'),V('n'),L(NIL))
finish=let('ans',call('cover',V('gs'),L(NIL)),ca(V('ans'),'option',(0,'no',L(CLOSED)),(1,'yes',tag('answer',2,V('yes')))))
good=let('gs',gs,finish)
fn('main','g',let('n',length(V('g')),eq(V('n'),L(0),L(INVALID),cond(call('rowsok',V('g'),V('n'),L(0)),good,L(INVALID)))))
nextrow=call('rowsok',V('g'),V('n'),inc(V('r')))
testrow=cond(call('rowok',V('g'),V('n'),V('r'),L(0)),nextrow,L(FALSE))
fn('rowsok','g n r',eq(V('r'),V('n'),L(TRUE),eq(length(get(V('g'),V('r'))),V('n'),testrow,L(FALSE))))
nextcell=call('rowok',V('g'),V('n'),V('r'),inc(V('c')))
testearlierrow=cond(call('earlierrow',V('g'),V('r'),V('c'),V('x')),nextcell,L(FALSE))
testearliercol=cond(call('earliercol',V('g'),V('r'),V('c'),V('x')),testearlierrow,L(FALSE))
testcell=let('x',cell(V('g'),V('r'),V('c')),lt(V('x'),V('n'),testearliercol,L(FALSE)))
fn('rowok','g n r c',eq(V('c'),V('n'),L(TRUE),testcell))
left=eq(cell(V('g'),V('r'),V('j')),V('x'),L(FALSE),call('earliercol',V('g'),V('r'),V('j'),V('x')))
fn('earliercol','g r k x',eq(V('k'),L(0),L(TRUE),let('j',dec(V('k')),left)))
up=eq(cell(V('g'),V('j'),V('c')),V('x'),L(FALSE),call('earlierrow',V('g'),V('j'),V('c'),V('x')))
fn('earlierrow','g k c x',eq(V('k'),L(0),L(TRUE),let('j',dec(V('k')),up)))
# Each transversal is a reversed list of (column, first symbol), one per row.
freshrest=call('fresh',V('c'),V('a'),tail(V('pt')))
testpair=eq(head(V('u')),V('c'),L(FALSE),eq(tail(V('u')),V('a'),L(FALSE),freshrest))
fn('fresh','c a p',listcase(V('p'),L(TRUE),'pt',let('u',head(V('pt')),testpair)))
fn('gen','g n r p acc',eq(V('r'),V('n'),consE(V('p'),V('acc')),call('scan',V('g'),V('n'),V('r'),L(0),V('p'),V('acc'))))
recgen=call('gen',V('g'),V('n'),inc(V('r')),consE(tup(V('c'),V('a')),V('p')),V('acc'))
nextacc=cond(call('fresh',V('c'),V('a'),V('p')),recgen,V('acc'))
nextscan=call('scan',V('g'),V('n'),V('r'),inc(V('c')),V('p'),V('nextacc'))
fn('scan','g n r c p acc',eq(V('c'),V('n'),V('acc'),let('a',cell(V('g'),V('r'),V('c')),let('nextacc',nextacc,nextscan))))
first=consE(tup(V('c'),cell(V('g'),L(0),V('c'))),L(NIL))
ps=call('gen',V('g'),V('n'),L(1),first,L(NIL))
nextgroups=call('groups',V('g'),V('n'),V('c'),consE(V('ps'),V('acc')))
fn('groups','g n k acc',eq(V('k'),L(0),V('acc'),let('c',dec(V('k')),let('ps',ps,nextgroups))))
# Equal length, reversed aligned paths. Only compare columns at same row.
disjointrest=call('disjoint',tail(V('pt')),tail(V('qt')))
testdisjoint=eq(head(head(V('pt'))),head(head(V('qt'))),L(FALSE),disjointrest)
fn('disjoint','p q',listcase(V('p'),L(TRUE),'pt',listcase(V('q'),L(FALSE),'qt',testdisjoint)))
testallfree=cond(call('disjoint',V('p'),head(V('ct'))),call('allfree',V('p'),tail(V('ct'))),L(FALSE))
fn('allfree','p ch',listcase(V('ch'),L(TRUE),'ct',testallfree))
fn('cover','gs ch',listcase(V('gs'),tag('option',1,V('ch')),'gt',call('trygroup',head(V('gt')),tail(V('gt')),V('ch'))))
retry=call('trygroup',tail(V('pt')),V('rest'),V('ch'))
next_cover=let('r',call('cover',V('rest'),consE(V('p'),V('ch'))),ca(V('r'),'option',(0,'no',retry),(1,'yes',V('r'))))
fn('trygroup','ps rest ch',listcase(V('ps'),L(NONE),'pt',let('p',head(V('pt')),cond(call('allfree',V('p'),V('ch')),next_cover,retry))))

class Pool:
    def __init__(self):self.by={};self.data={}
    def intern(self,v):
        if v in self.by:return self.by[v]
        if type(v)==int:data=v
        elif isinstance(v,Case):data=['case',v.name,{'list':2,'truth':2,'option':2,'answer':3}[v.name],v.j,self.intern(v.v)]
        elif isinstance(v,tuple):data=['tuple',[self.intern(x) for x in v]]
        else:raise TypeError(v)
        k='p'+str(len(self.data));self.data[k]=data;self.by[v]=k;return k

def compileP(g):
    pool=Pool();inputlabel=pool.intern(g);eps=pool.intern(EPS);defs={}
    for name,(args,body) in P.items():
        sites={};counter=0
        def walk(e,env):
            nonlocal counter
            k='s'+str(counter);counter+=1;op=e[0]
            if op=='v':node=['local',env[e[1]]]
            elif op=='lit':node=['literal',pool.intern(e[1])]
            elif op=='call':node=['call',e[1],[walk(x,env) for x in e[2]]]
            elif op=='let':
                _,x,a,b=e;node=['let',walk(a,env),walk(b,{**env,x:name+'.'+k})]
            elif op=='tuple':node=['tuple',[walk(x,env) for x in e[1]]]
            elif op=='tag':node=['case',e[1],e[2],walk(e[3],env)]
            elif op=='case':
                node=['case_of',walk(e[1],env),e[2],[[j,walk(b,{**env,x:name+'.'+k+'.b'+str(i)})] for i,(j,x,b) in enumerate(e[3])],None]
            elif op=='get':node=['get',walk(e[1],env),walk(e[2],env)]
            elif op=='length':node=['length',walk(e[1],env)]
            elif op=='prim':node=['prim',e[1],[walk(e[2],env),walk(e[3],env)]]
            else:raise ValueError(op)
            sites[k]=node;return k
        root=walk(body,{a:name+'.'+a for a in args});defs[name]={'parameters':args,'sites':sites,'root':root}
    doc=dict(batch='dot0279',start='candidate',context=dict(admission='A0',admission_map='M0',build='H0',descriptors=dict(canonical='K0',hash='e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e',profile='a3b-pair'),export='b',program='P0',schedule='no-external-interruption',scope='serial-root'),pool=pool.data,admissions={'input':inputlabel},offered=['input'],grant={'W':0,'C':0},declarations=[['list',2],['answer',3]],builtin_pool=[eps],program=dict(entry='main',definitions=defs),selection=['main','entry',1])
    return doc,{v:k for k,v in pool.by.items()}

def bits(x):return max(1,x.bit_length())
def h(x):return bits(x) if type(x)==int else 1
class Cap(Exception):pass
class Meter:
    def __init__(self,cap):self.W=self.C=self.paid=self.lets=self.analyses=0;self.cap=cap;self.rows=Counter();self.calls=Counter();self.cache={}
    def pay(self,n,w,c):
        self.W+=w;self.C+=c;self.paid+=1;self.rows[n]+=1
        if self.paid>self.cap:raise Cap('paid-event bound')
    def eval(self,e,env):
        op=e[0]
        if op=='v':self.pay('local.read',1,0); return env[e[1]]
        if op=='lit':self.pay('literal.read',1,0);return e[1]
        if op=='let':
            v=self.eval(e[2],env);self.lets+=1;return self.eval(e[3],{**env,e[1]:v})
        if op=='case':
            v=self.eval(e[1],env);assert isinstance(v,Case) and v.name==e[2]
            self.analyses+=1
            for j,x,b in e[3]:
                if j==v.j:return self.eval(b,{**env,x:v.v})
            raise AssertionError('coverage')
        if op=='call':
            v=tuple(self.eval(x,env) for x in e[2]);self.pay('call.ordinary',1,0);self.calls[e[1]]+=1
            a,b=P[e[1]];assert len(a)==len(v)
            return self.eval(b,dict(zip(a,v)))
        if op=='tuple':
            v=tuple(self.eval(x,env) for x in e[1]);self.pay('tuple.form',sum(map(h,v))+len(v)+1,len(v)+1);return v
        if op=='tag':
            v=self.eval(e[3],env);self.pay('case.form',h(v)+2,2);return Case(e[1],e[2],v)
        if op=='length':
            v=self.eval(e[1],env);assert isinstance(v,tuple)
            self.pay('length.tuple',1+bits(len(v)),bits(len(v)));return len(v)
        if op=='get':
            a,b=self.eval(e[1],env),self.eval(e[2],env);assert isinstance(a,tuple) and type(b)==int and b<len(a)
            self.pay('get.inside',2+bits(b),0);return a[b]
        if op=='prim':
            a,b=self.eval(e[2],env),self.eval(e[3],env);assert type(a)==type(b)==int
            u,v=bits(a),bits(b);m=max(u,v);p=bits(2*(u+v+2))
            if e[1]=='add':
                r=a+b;self.pay('add.natural',u+v+3*(m+1)+4*p,bits(r));return r
            if e[1]=='sub':
                r=max(0,a-b);self.pay('sub.natural',u+v+u+2*(m+1)+4*p,bits(r));return r
            assert e[1]=='compare';self.pay('compare.same-width' if u==v else 'compare.different-width',u+v+4+4*p+2*m*(u==v),2);return Case('order',0 if a<b else 1 if a==b else 2,EPS)
        raise AssertionError(op)
    def run(self,g):
        self.pay('top.entry',1,0);self.calls['main']+=1;return self.eval(P['main'][1],{'g':g})
    def metrics(self):return dict(W=self.W,C=self.C,paid=self.paid,lets=self.lets,analyses=self.analyses,logical_lines=self.paid+self.lets+2*self.analyses+1,rows=dict(self.rows),calls=dict(self.calls))

# Generate reduced squares: first row and first column are 0,...,n-1.
# Bounded, row permutations by lexicographic enumeration independent of E3 program.
def reduced(n,cap=5000000):
    tries=0;totals=[0]*(n+1);by=[[p for p in permutations(range(n)) if p[0]==r] for r in range(n)]
    g=[tuple(range(n))];seen=[{i} for i in range(n)];out=[];totals[1]=1
    def rec(r):
        nonlocal tries
        if r==n:out.append(tuple(g));return
        for p in by[r]:
            tries+=1
            if tries>cap:raise Cap('reduced row candidate')
            if any(p[c] in seen[c] for c in range(n)):continue
            g.append(p)
            for c in range(n):seen[c].add(p[c])
            totals[r+1]+=1;rec(r+1)
            for c in range(n):seen[c].remove(p[c])
            g.pop()
    rec(1)
    return out,tries,totals

def decode_mate(g,ans):
    assert ans.name=='answer'
    if ans.j!=2:return None
    n=len(g);ps=tolist(ans.v);assert len(ps)==n
    m=[[-1]*n for _ in range(n)]
    for k,p in zip(range(n-1,-1,-1),ps):
        v=tolist(p);assert len(v)==n
        for r,(c,a) in zip(range(n-1,-1,-1),v):
            assert a==g[r][c] and m[r][c]==-1
            m[r][c]=k
    return m

def direct_valid(g,m):
    n=len(g);s=set(range(n))
    return len(m)==n and all(set(r)==s and len(r)==n for r in m) and all({m[r][c] for r in range(n)}==s for c in range(n)) and len({(g[r][c],m[r][c]) for r in range(n) for c in range(n)})==n*n

def emit_text(e):
    op=e[0]
    if op=='v':return e[1]
    if op=='lit':
        if type(e[1])==int:return str(e[1])
        return {NIL:'nil',TRUE:'true',FALSE:'false',NONE:'none',INVALID:'invalid',CLOSED:'closed'}[e[1]]
    if op=='let':return 'let '+e[1]+' = '+emit_text(e[2])+' in '+emit_text(e[3])
    if op=='case':return 'case '+emit_text(e[1])+' of '+ ' | '.join(f'{e[2]}.{j}({x}) => {emit_text(b)}' for j,x,b in e[3])
    if op=='tuple':return '('+', '.join(map(emit_text,e[1]))+')'
    if op=='tag':return f'{e[1]}.{e[2]}({emit_text(e[3])})'
    if op=='call':return e[1]+'('+', '.join(map(emit_text,e[2]))+')'
    if op=='get':return 'get('+emit_text(e[1])+', '+emit_text(e[2])+')'
    if op=='length':return 'length('+emit_text(e[1])+')'
    if op=='prim':return e[1]+'('+emit_text(e[2])+', '+emit_text(e[3])+')'
    raise AssertionError(op)

def main():
    # syntax printed from identical symbolic site tree, no hidden interpreter-side primitive
    text='''# Complete proposed E3 definitions\n\nEach case arm covers the choice, with a fresh written payload binder; dotted names and occurrence IDs in the JSON are resolved by the generator. Literals nil, true, false, none, invalid, closed are distinct admitted pool references, respectively list.0(eps), truth.1(eps), truth.0(eps), option.0(eps), answer.0(eps), answer.1(eps), eps is the empty tuple. A list cons is a paid case + tuple formation; no hidden operation. Parenthesized tuples are written tuples. Every repeated expression is a separate occurrence. The two declared choices are list/2 and answer/3, built-ins are not redeclared. Input is a tuple of tuples of naturals. Output answer.2 encodes a mate by labelled transversals, answer.1 means exhaustive closed, answer.0 malformed within that domain. Actual E3 descriptor and reader NOT RUN.\n\n```text\n'''
    for f,(a,b) in P.items():text+=f'{f}({", ".join(a)}) = {emit_text(b)}\n\n'
    (D/'PROGRAM.md').write_text(text+'```\n')
    cases=[];allpaid=0;summaries={};startdocs={}
    for n in (3,4,5,6):
        squares,attempts,totals=reduced(n)
        print('reduced',n,len(squares),attempts,totals,flush=True)
        summaries[n]={'reduced':len(squares),'row_attempts':attempts,'prefix_counts':totals}
        # complete list at n6 is stored as compact strings, not mate-tested
        if n==6:
            for part,chunk in enumerate((squares[:4704],squares[4704:]),1):
                (D/f'REDUCED6-{part:02}.txt').write_text(''.join(''.join(str(x) for row in g for x in row)+'\n' for g in chunk))
            # file later split if exceeds packet limit
            continue
        for i,g in enumerate(squares):
            m=Meter(30000000-allpaid)
            res=m.run(g);met=m.metrics();allpaid+=m.paid
            mate=decode_mate(g,res)
            assert res.j in (1,2) and (mate is None or direct_valid(g,mate))
            row=dict(n=n,index=i,L=g,answer=res.j,mate=mate,**met);cases.append(row)
            print('model',n,i,res.j,met['paid'],met['W'],met['C'],flush=True)
            if n==4 and res.j not in startdocs:
                doc,_=compileP(g);doc['start']='with-mate' if res.j==2 else 'closed';doc['grant']={'W':m.W,'C':m.C};(D/('START-'+doc['start']+'.json')).write_text(json.dumps(doc,separators=(',',':'))+'\n');startdocs[res.j]=row
        summaries[n].update({k:sum(r[k] for r in cases if r['n']==n) for k in ('W','C','paid','lets','analyses','logical_lines')})
        summaries[n]['with_mate']=sum(r['answer']==2 for r in cases if r['n']==n)
    control=[(),((0,1),(1,)),((0,0),(1,0)),((0,1),(0,1)),((0,2),(1,0))]
    for g in control:
        m=Meter(30000000-allpaid);res=m.run(g);allpaid+=m.paid;assert res==INVALID
    assert len(startdocs)==2
    (D/'RUNS.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in cases))
    (D/'COUNTS.json').write_text(json.dumps(summaries,indent=2)+'\n')
    (D/'START-ANSWERS.json').write_text(json.dumps(startdocs,indent=2)+'\n')
    print('all model cases',len(cases),'paid incl malformed',allpaid,'malformed',len(control),flush=True)
if __name__=='__main__':main()
