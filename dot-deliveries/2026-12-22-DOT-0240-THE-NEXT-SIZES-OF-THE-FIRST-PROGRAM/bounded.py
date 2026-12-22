"""Fixed H4/H6/H8 paper meter; no production imports or arbitrary start input."""
import copy,hashlib,itertools,json,math
from collections import Counter,defaultdict
from pathlib import Path
BASE=Path('../inputs/dot-deliveries/2026-12-21-DOT-0178-ONE-PROGRAM-ANY-SIZE/programs/H8.json')
SIZES=(4,6,8); CAP=3000000
def bits(n): return max(1,n.bit_length())
def digest(obj): return hashlib.sha256(json.dumps(obj,separators=(',',':'),sort_keys=True).encode('utf8')).hexdigest()

# The stipulated eight-position form. Each written position gets its own site.
def rank_sites():
    S={}
    def add(expr,scope):
        p='n%04d'%len(S); S[p]=None
        k=expr[0]
        if k=='v': row=['local',scope[expr[1]]]
        elif k=='l': row=['literal','v'+str(expr[1])]
        elif k=='tuple': row=['tuple',[add(e,scope) for e in expr[1:]]]
        elif k=='case': row=['case',expr[1],expr[2],add(expr[3],scope)]
        elif k=='get': row=['get',add(expr[1],scope),add(expr[2],scope)]
        elif k=='call': row=['call','xorrows',[add(e,scope) for e in expr[1:]]]
        elif k=='let':
            i=add(expr[2],scope)
            row=['let',i,add(expr[3],{**scope,expr[1]:'xorrows.'+p})]
        elif k=='of':
            sub=add(expr[1],scope); arms=[]
            for i,(ordinal,name,body) in enumerate(expr[3]):
                arms.append([ordinal,add(body,{**scope,name:f'xorrows.{p}.b{i}'})])
            row=['case_of',sub,expr[2],arms,None]
        else: raise AssertionError(k)
        S[p]=row; return p
    def v(n):return ('v',n)
    def g(w,i):return ('get',w,('l',i))
    def c(h,t):return ('case','seq',1,('tuple',h,t))
    nil=('case','seq',0,('tuple',))
    def of(w,tag,zero,bind,one):return ('of',w,tag,((0,'unused',zero),(1,bind,one)))
    def x(p,q):
        a,b=g(v(p),0),g(v(q),0)
        return of(a,'bit',b,'unused2',of(b,'bit',v('one'),'unused3',v('zero')))
    def prepend(i,t):
        for j in range(i,0,-1):t=c(v('z'+str(j)),t)
        return t
    tail=('call',g(v('a8'),1),g(v('b8'),1),v('out'),v('zero'),v('one'))
    expr=prepend(7,c(x('a8','b8'),tail))
    for i in range(8,0,-1):
        a,b=f'a{i}',f'b{i}'
        if i<8:expr=('let',f'z{i}',x(a,b),expr)
        ax,bx=(v('a'),v('b')) if i==1 else (g(v(f'a{i-1}'),1),g(v(f'b{i-1}'),1))
        expr=of(ax,'seq',prepend(i-1,nil),a,of(bx,'seq',nil,b,expr))
    params=['a','b','out','zero','one']
    root=add(expr,{p:'xorrows.'+p for p in params})
    return {'parameters':params,'root':root,'sites':S}

class Node:
    __slots__=('kind','data','child','size','refs')
    def __init__(self,kind,data,child):
        self.kind=kind;self.data=data;self.child=child
        self.size=bits(data) if kind=='n' else (1+len(child) if kind=='t' else 2)
        self.refs=1
class Tail(Exception):
    def __init__(self,args): self.args_=args
PH={'pairings':'pairs','timefuel':'clock','matrix':'matrix','eliminate':'rank'}

class Run:
    def __init__(self,d,t,arm):
        self.d=d;self.t=t;self.arm=arm
        self.defs=d['program']['definitions'];self.W=self.C=self.step=0
        self.depth=self.maxdepth=0;self.phase='outer'
        self.block=self.cells=self.refs=0
        self.peaks={k:[0,0,'admission'] for k in ('blocks','cells','all_refs','one_block_refs')}
        self.by=defaultdict(lambda:[0,0,0]);self.parts=defaultdict(lambda:[0,0,0]);self.record=defaultdict(lambda:[0,0,0])
        self.calls=Counter();self.milestones=[];self.tables={};self.xorcells=0
        self.pool={k:self.new('n',n,()) for k,n in d['pool'].items()}
        self.empty=self.new('t',None,())
        self.none=self.new('c',('option',0),(self.empty,))
    def mark(self,key,v):
        if v>self.peaks[key][0]:self.peaks[key]=[v,self.step,self.phase]
    def hold(self,n):
        n.refs+=1;self.refs+=1
        self.mark('one_block_refs',n.refs);self.mark('all_refs',self.refs)
        return n
    def new(self,k,v,children):
        n=Node(k,v,children)
        self.block+=1;self.cells+=n.size;self.refs+=1
        self.mark('blocks',self.block);self.mark('cells',self.cells)
        self.mark('all_refs',self.refs);self.mark('one_block_refs',1)
        for x in children:self.hold(x)
        return n
    def drop(self,n):
        assert n.refs>0;n.refs-=1;self.refs-=1
        if n.refs==0:
            self.block-=1;self.cells-=n.size
            for x in reversed(n.child):self.drop(x)
    def release(self,xs):
        for x in reversed(xs):self.drop(x)
    def rec(self,kind,fn,site,w=0,c=0):
        # Precisely defined stand-in: ASCII LF record kind,site,paid-prefix,
        # cumulative charges, local W/C. Not a full edition record.
        n=len(f'{kind}|{fn}|{site}|{self.step}|{self.W}|{self.C}|{w}|{c}\n')
        v=self.record[kind];v[0]+=1;v[1]+=n;v[2]=max(v[2],n)
    def pay(self,fn,site,k,w,c):
        self.step+=1;assert self.step<=CAP
        self.W+=w;self.C+=c
        for row in (self.by[k],self.parts[self.phase]):
            row[0]+=1;row[1]+=w;row[2]+=c
        self.rec(k,fn,site,w,c)
    def h(self,n):return bits(n.data) if n.kind=='n' else 1
    def seq(self,v):
        out=[]
        while v.kind=='c' and v.data==('seq',1):
            assert len(out)<=105
            p=v.child[0];out.append(p.child[0]);v=p.child[1]
        assert v.kind=='c' and v.data==('seq',0)
        return out
    def rowbits(self,v):return [x.data[1] for x in self.seq(v)]
    def pairs(self,v):return [[a.data for a in x.child[0].child[:self.t]] for x in self.seq(v)]
    def checkpoint(self,label,obj):
        self.milestones.append({'label':label,'step':self.step,'spent':[self.W,self.C],'digest':digest(obj)})
    def invoke(self,fn,args):
        self.depth+=1;self.maxdepth=max(self.depth,self.maxdepth)
        assert self.depth<=64
        startphase=self.phase;phase=PH.get(fn) if self.depth==2 else None
        if phase:self.phase=phase
        self.calls[fn]+=1
        dd=self.defs[fn]
        try:
            while True:
                env={fn+'.'+k:x for k,x in zip(dd['parameters'],args)}
                try:
                    v=self.expr(fn,dd['root'],env,True)
                except Tail as tt:
                    self.release(args);args=tt.args_;self.calls[fn]+=1
                    continue
                break
            if phase=='pairs':
                obj=self.pairs(v);self.tables['mates']=obj[::-1];self.checkpoint('pairings-return',obj)
            elif phase=='matrix':
                obj=[self.rowbits(r) for r in self.seq(v)];self.tables['table']=obj;self.checkpoint('matrix-return',obj)
            elif phase=='rank':self.checkpoint('rank-return',v.data)
            elif phase=='clock':self.checkpoint('clock-return',self.t//2)
            if fn=='row':
                m=self.calls['matrix'] # matrix self visits include completed row count plus initial
                if self.t<8 or m%5==1 or m==105:
                    self.checkpoint('matrix-row-'+str(m),self.rowbits(v))
            return v
        finally:
            self.release(args);self.depth-=1;self.phase=startphase
    def expr(self,f,s,env,tail=False):
        r=self.defs[f]['sites'][s];k=r[0]
        if k=='local' or k=='literal':
            self.pay(f,s,k,1,0);return self.hold(env[r[1]] if k=='local' else self.pool[r[1]])
        if k=='let':
            x=self.expr(f,r[1],env);key=f+'.'+s;env[key]=x
            self.rec('let-extension',f,s)
            try:return self.expr(f,r[2],env,tail)
            finally:del env[key];self.drop(x)
        if k=='case_of':
            self.rec('analysis-enter',f,s);x=self.expr(f,r[1],env)
            self.rec('analysis-select',f,s)
            body=None;key=None;bind=None
            if x.kind=='c' and x.data[0]==r[2]:
                for i,(tag,y) in enumerate(r[3]):
                    if x.data[1]==tag:
                        body=y;key=f+'.'+s+'.b'+str(i);bind=self.hold(x.child[0]);env[key]=bind;break
                else:body=r[4]
            self.drop(x)
            if body is None:return self.hold(self.none)
            try:return self.expr(f,body,env,tail)
            finally:
                if bind is not None:del env[key];self.drop(bind)
        if k=='call':
            args=[self.expr(f,x,env) for x in r[2]]
            target=r[1];self.pay(f,s,'call',1,0)
            if tail and target==f:raise Tail(args)
            return self.invoke(target,args)
        if k=='tuple':
            a=[self.expr(f,x,env) for x in r[1]]
            self.pay(f,s,k,sum(self.h(x)+1 for x in a)+1,len(a)+1)
            n=self.new('t',None,tuple(a));self.release(a);return n
        if k=='case':
            a=self.expr(f,r[3],env);self.pay(f,s,k,self.h(a)+2,2)
            n=self.new('c',(r[1],r[2]),(a,));self.drop(a)
            if f=='xorrows' and r[1]=='seq' and r[2]==1:self.xorcells+=1
            return n
        if k=='get':
            a,b=self.expr(f,r[1],env),self.expr(f,r[2],env)
            self.pay(f,s,k,self.h(a)+self.h(b)+1,0)
            n=self.hold(a.child[b.data] if a.kind=='t' and b.kind=='n' and b.data<len(a.child) else self.none)
            self.release([a,b]);return n
        assert k=='prim' and r[1] in ('add','compare')
        a,b=[self.expr(f,x,env) for x in r[2]]
        op=r[1];assert a.kind==b.kind=='n'
        x,y=a.data,b.data;aa,bb=bits(x),bits(y);p=bits(2*(aa+bb+2));m=max(aa,bb)
        if op=='add':
            z=x+y;self.pay(f,s,op,aa+bb+3*(m+1)+4*p,bits(z));n=self.new('n',z,())
        else:
            self.pay(f,s,op,aa+bb+4+4*p+(2*m if aa==bb else 0),2)
            n=self.new('c',('order',0 if x<y else 1 if x==y else 2),(self.empty,))
        self.release([a,b]);return n
    def go(self):
        self.pay('main','entry','entry',1,0)
        v=self.invoke('main',[self.hold(self.pool['v'+str(self.t)])]);answer=v.data;self.drop(v)
        # At ordinary return only the admission roots remain in this model.
        seed=[self.none,self.empty,*self.pool.values()]
        self.release(seed)
        assert (self.block,self.cells,self.refs)==(0,0,0)
        return dict(t=self.t,arm=self.arm,answer=answer,paid=self.step,W=self.W,C=self.C,
            frames=self.maxdepth,peaks=self.peaks,by=dict(self.by),phases=dict(self.parts),
            records=dict(self.record),calls=dict(self.calls),milestones=self.milestones,
            tables=self.tables,xor_seq_cells=self.xorcells)

def control(t):
    # Independent small graph-specific truth: select disjoint edge sets, then
    # union BFS on both coloured matchings. Fixed t<=8 only.
    edges=list(itertools.combinations(range(t),2)); ps=set()
    for es in itertools.combinations(edges,t//2):
        if len({x for e in es for x in e})==t:
            p=[-1]*t
            for x,y in es:p[x]=y;p[y]=x
            ps.add(tuple(p))
    return ps
def connected(a,b):
    seen={0};todo=[0]
    while todo:
        k=todo.pop()
        for v in (a[k],b[k]):
            if v not in seen:seen.add(v);todo.append(v)
    return int(len(seen)==len(a))
def verify(z):
    t=z['t'];ps=tuple(map(tuple,z['tables']['mates']));mat=z['tables']['table']
    assert len(ps)==len(set(ps))=={4:3,6:15,8:105}[t] and set(ps)==control(t)
    assert mat==[[connected(a,b) for b in ps] for a in ps]
    # Dedicated tiny known-result check: explicitly count span, bounded at 256.
    span={0}
    for row in mat:
        b=sum(x<<i for i,x in enumerate(row));span|={x^b for x in span}
        assert len(span)<=256
    rank={4:2,16:4,256:8}[len(span)];assert rank==z['answer']
    return dict(pairings=len(ps),entries=len(ps)**2,ones=sum(map(sum,mat)),span=len(span),rank=rank,table_sha=digest(mat))
def main():
    Path('starts').mkdir(exist_ok=True)
    for t in SIZES:
        old=None
        for arm in ('fold','eight'):
            d=json.loads(BASE.read_text())
            d['admissions']['h0']='v'+str(t)
            if arm=='eight':d['program']['definitions']['xorrows']=rank_sites()
            r=Run(d,t,arm).go()
            r['control']=verify(r)
            if old is not None:assert old==r['tables']
            old=r['tables']
            d['grant']={'W':r['W'],'C':r['C']}
            (Path('starts')/f'H{t}-{arm}.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
            Path(f'COUNTS-{t}-{arm}.json').write_text(json.dumps(r,indent=1)+'\n')
            print(t,arm,r['paid'],r['W'],r['C'],r['frames'],r['control'],flush=True)
if __name__=='__main__': main()
