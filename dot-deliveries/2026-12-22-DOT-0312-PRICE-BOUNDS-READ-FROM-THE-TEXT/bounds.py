"""Trusted local abstract inference rules; built-ins only. No evaluator, no external code."""
class Unknown(Exception): pass
ZERO=((0,0,0),(0,0,0))
EMPTY=(('t',()),)
NONE=(('c','option',0,EMPTY),)
LIMIT_WIDTH=1024
LIMIT_DOMAIN=512
LIMIT_STATES=4096
LIMIT_DEPTH=120

def bits(n): return max(1,n.bit_length())
def dom(*shapes):
    out=tuple(sorted(set(shapes),key=repr))
    if len(out)>LIMIT_DOMAIN: raise Unknown('domain-cap')
    return out

def nat(a,b=None):
    if b is None:b=a
    if a<0 or b<a or bits(b)>LIMIT_WIDTH:raise Unknown('natural-width-cap-or-invalid-interval')
    return ('n',a,b)

def width_shape(a):
    if a[0]=='n':return (bits(a[1]),bits(a[2]))
    if a[0] in ('t','c'):return (1,1)
    raise Unknown('unknown-shape')

def width(D):
    if not D:return None
    return min(width_shape(a)[0] for a in D),max(width_shape(a)[1] for a in D)

def join(*rs):
    rs=[r for r in rs if r is not None]
    if not rs:return None
    return tuple(min(r[0][i] for r in rs) for i in range(3)),tuple(max(r[1][i] for r in rs) for i in range(3))

def plus(a,b):
    if a is None or b is None:return None
    return tuple(x+y for x,y in zip(a[0],b[0])),tuple(x+y for x,y in zip(a[1],b[1]))

def paid(w0,w1,c0,c1):return ((w0,c0,1),(w1,c1,1))
def ok(D,c=ZERO):return (D,c,None)
def fail(c=ZERO):return ((),None,c)
def union(*outs):
    if not outs:return ((),None,None)
    return dom(*(v for o in outs for v in o[0])),join(*(o[1] for o in outs)),join(*(o[2] for o in outs))
def prefix(p,o):return(o[0],plus(p,o[1]),plus(p,o[2]))
def merge_fail(o,f):return(o[0],o[1],join(o[2],f))

def values(doc):
    cache={};active=set()
    def get(k,deep=0):
        if deep>LIMIT_DEPTH:raise Unknown('pool-depth-cap')
        if k in cache:return cache[k]
        if k in active:raise Unknown('pool-cycle')
        active.add(k);x=doc['pool'][k]
        if type(x) is int:s=nat(x)
        elif x[0]=='natural':s=nat(int(x[2][::-1],2))
        elif x[0]=='tuple':s=('t',tuple(get(c,deep+1) for c in x[1]))
        elif x[0]=='case':s=('c',x[1],x[3],get(x[4],deep+1))
        else:raise Unknown('pool-form')
        active.remove(k);cache[k]=dom(s);return cache[k]
    return {k:get(k) for k in doc['pool']}

def widths_only(D):
    out=[]
    for s in D:
        if s[0]=='n':
            a,b=width_shape(s);out.append(nat(0 if a==1 else 1<<(a-1),(1<<b)-1))
        elif s[0]=='t':out.append(('t',tuple(widths_only(x) for x in s[1])))
        elif s[0]=='c':out.append(('c',s[1],s[2],widths_only(s[3])))
        else:raise Unknown('shape')
    return dom(*out)

def product(Ds):
    count=1
    for D in Ds:
        count*=len(D)
        if count>LIMIT_DOMAIN:raise Unknown('product-cap')
    rows=[()]
    for D in Ds:rows=[r+(s,) for r in rows for s in D]
    return rows

def matches(pattern,D,prefix_name):
    """Return possible, necessary, and overapproximation of successful bindings."""
    if pattern[0]=='var':return bool(D),True,{prefix_name+pattern[1]:D}
    if pattern[0]!='con':raise Unknown('pattern')
    possible=[];necessary=True;binds={}
    for s in D:
        if s[0]!='c' or s[1:3]!=(pattern[1],pattern[2]):necessary=False;continue
        if not pattern[3]:
            may=EMPTY[0] in s[3];must=s[3]==EMPTY;b={}
        else:may,must,b=matches(pattern[3][0],s[3],prefix_name)
        if not must:necessary=False
        if may:
            possible.append(s)
            for name,V in b.items():binds[name]=dom(*(binds.get(name,())+V))
    return bool(possible),necessary,binds

def price(row,D,c,policy):
    return ok(D,policy(row,c) if policy else c)

def prim(op,A,B,policy=None):
    outs=[]
    for a,b in product([A,B]):
        al,ah=width_shape(a);bl,bh=width_shape(b)
        if a[0]!='n' or b[0]!='n':
            outs.append(price(op+'.wrong-kind',NONE,paid(al+bl+1,ah+bh+1,0,0),policy));continue
        m0,m1=max(al,bl),max(ah,bh);p0,p1=bits(2*(al+bl+2)),bits(2*(ah+bh+2))
        if op=='add':
            r=nat(a[1]+b[1],a[2]+b[2]);cl,ch=width_shape(r)
            outs.append(price('add.natural',dom(r),paid(al+bl+3*(m0+1)+4*p0,ah+bh+3*(m1+1)+4*p1,cl,ch),policy))
        elif op=='sub':
            r=nat(max(0,a[1]-b[2]),max(0,a[2]-b[1]));cl,ch=width_shape(r)
            outs.append(price('sub.natural',dom(r),paid(2*al+bl+4*p0+2*(m0+1),2*ah+bh+4*p1+2*(m1+1),cl,ch),policy))
        elif op=='compare':
            tags=[]
            if a[1]<b[2]:tags.append(0)
            if max(a[1],b[1])<=min(a[2],b[2]):tags.append(1)
            if a[2]>b[1]:tags.append(2)
            D=dom(*( ('c','order',j,EMPTY) for j in tags))
            same_possible=max(al,bl)<=min(ah,bh);same_certain=al==ah==bl==bh
            lo=al+bl+4+4*p0+(2*m0 if same_certain else 0)
            hi=ah+bh+4+4*p1+(2*m1 if same_possible else 0)
            row='compare.same-width' if same_certain else 'compare.mixed-width' if same_possible else 'compare.different-width'
            outs.append(price(row,D,paid(lo,hi,2,2),policy))
        else:raise Unknown('primitive')
    return union(*outs)

def getop(T,I,policy=None):
    outs=[]
    for t,i in product([T,I]):
        if t[0]=='t' and i[0]=='n':
            j=len(t[1]);a,b=i[1],min(i[2],j-1)
            if a<=b:
                R=dom(*(s for k in range(a,b+1) for s in t[1][k]))
                outs.append(price('get.inside',R,paid(2+bits(a),2+bits(b),0,0),policy))
            if i[2]>=j:
                a=max(i[1],j);outs.append(price('get.outside',NONE,paid(2+bits(a),2+bits(i[2]),0,0),policy))
        else:
            a,b=width_shape(t);c,d=width_shape(i)
            outs.append(price('get.wrong-kind',NONE,paid(a+c+1,b+d+1,0,0),policy))
    return union(*outs)

def lengthop(T,policy=None):
    outs=[]
    for t in T:
        if t[0]=='t':
            j=len(t[1]);b=bits(j);outs.append(price('length.tuple',dom(nat(j)),paid(1+b,1+b,b,b),policy))
        else:
            lo,hi=width_shape(t);outs.append(price('length.wrong-kind',NONE,paid(lo+1,hi+1,0,0),policy))
    return union(*outs)

class Engine:
    def __init__(self,doc,policy=None,fault=None):
        self.doc=doc;self.defs=doc['program']['definitions'];self.pool=values(doc);self.policy=policy;self.fault=fault;self.steps=0
    def definition(self,d,args,resolve):
        D=self.defs[d]
        if len(args)!=len(D['parameters']):raise Unknown('arity')
        if 'root' in D:return self.expr(d,D['root'],dict(zip((d+'.'+p for p in D['parameters']),args)),resolve)
        # Ordered, complete heads. May-match paths are unioned, certain match stops later heads.
        outs=[]
        for k,r in enumerate(D['rules']):
            may=True;must=True;bind={}
            if len(r['patterns'])!=len(args):raise Unknown('head-arity')
            for p,V in zip(r['patterns'],args):
                a,b,local=matches(p,V,d+'.r'+str(k)+'.');may&=a;must&=b
                if set(bind)&set(local):raise Unknown('duplicate-pattern-binder')
                bind.update(local)
            if may:outs.append(self.expr(d,r['body'],bind,resolve))
            if must:break
        else:outs.append(fail())
        return union(*outs)
    def expr(self,d,s,e,resolve,depth=0):
        self.steps+=1
        if depth>LIMIT_DEPTH or self.steps>200000:raise Unknown('inference-cap')
        n=self.defs[d]['sites'][s];k=n[0];child=lambda c:self.expr(d,c,e,resolve,depth+1)
        def seq(children):
            p=ZERO;fs=None;vs=[]
            for c in children:
                O=child(c);fs=join(fs,plus(p,O[2]))
                if O[1] is None:return None,(),fs
                vs.append(O[0]);p=plus(p,O[1])
            return p,tuple(vs),fs
        pol=self.policy
        if k=='literal':return price('literal.read',self.pool[n[1]],paid(1,1,0,0),pol)
        if k=='local':return price('local.read',e[n[1]],paid(1,1,0,0),pol)
        if k=='let':
            a=child(n[1]);o=fail(a[2]) if a[1] is None else prefix(a[1],self.expr(d,n[2],{**e,d+'.'+s:a[0]},resolve,depth+1))
            return merge_fail(o,a[2])
        if k=='case_of':
            a=child(n[1]);outs=[]
            if a[1] is not None:
                for v in a[0]:
                    if v[0]!='c' or v[1]!=n[2]:outs.append(ok(NONE));continue
                    for i,(tag,b) in enumerate(n[3]):
                        if v[2]==tag:outs.append(self.expr(d,b,{**e,d+'.'+s+'.b'+str(i):v[3]},resolve,depth+1));break
                    else:
                        if n[4] is None:raise Unknown('coverage')
                        outs.append(child(n[4]))
            return merge_fail(prefix(a[1],union(*outs)),a[2])
        children=n[1] if k=='tuple' else [n[3]] if k=='case' else n[2] if k in ('call','prim') else n[1:] if k in ('get','length') else None
        if children is None:raise Unknown('unsupported-form:'+k)
        if self.fault=='repeat-once' and k=='prim' and children[0]==children[1]:
            p,vs,fs=seq(children[:1]);vs=vs+vs
        else:p,vs,fs=seq(children)
        if p is None:return fail(fs)
        if k=='tuple':
            j=len(vs);hs=list(map(width,vs));lo=sum(x[0] for x in hs);hi=sum(x[1] for x in hs)
            o=price('tuple.form',dom(('t',vs)),paid(lo+j+1,hi+j+1,j+1,j+1),pol)
        elif k=='case':
            lo,hi=width(vs[0]);o=price('case.form',dom(('c',n[1],n[2],vs[0])),paid(lo+2,hi+2,2,2),pol)
        elif k=='call':
            r=price('call.ordinary',EMPTY,paid(1,1,0,0),pol)[1]
            o=prefix(r,resolve(n[1],vs))
            if self.fault=='drop-call-failure':o=(o[0],o[1],ZERO if o[2] is not None else None)
        elif k=='prim':o=prim(n[1],vs[0],vs[1],pol)
        elif k=='length':o=lengthop(vs[0],pol)
        else:o=getop(vs[0],vs[1],pol)
        return merge_fail(prefix(p,o),fs)


def start_args(doc):
    return (widths_only(values(doc)[doc['admissions'][doc['offered'][0]]]),)

def overall(doc,body,policy=None):
    if body is None:return {'return':None,'failure':None,'ideal':ZERO,'prefix':ZERO,'result_width':None,'funded':False,'preentry':True}
    e=paid(1,1,0,0);e=policy('top.entry',e) if policy else e
    o=prefix(e,body);ideal=join(o[1],o[2]);W,C=doc['grant']['W'],doc['grant']['C']
    if ideal is None:raise Unknown('no-complete-path')
    funded=W>=ideal[1][0] and C>=ideal[1][1] and doc['context']['schedule']=='no-external-interruption'
    if funded:bounds=ideal
    else:bounds=((0,0,0),(min(W,ideal[1][0]),min(C,ideal[1][1]),min(W,ideal[1][2])))
    return {'return':o[1],'failure':o[2],'ideal':ideal,'prefix':bounds,'result_width':width(o[0]),'funded':funded,'preentry':False}
