#!/usr/bin/env python3
"""Independent E3 rival sources. No evaluator or E4 code consulted."""
import json,sys
sys.set_int_max_str_digits(0)
OPS=('eq','lt','le','min','max','mul','quotient','remainder','bit','mask')
def lit(v): return ('lit',v)
def n(v): return lit(v)
def var(x): return ('var',x)
def prim(op,a,b): return ('prim',op,a,b)
def add(a,b): return prim('add',a,b)
def sub(a,b): return prim('sub',a,b)
def cmp(a,b): return prim('compare',a,b)
def call(f,*a): return ('call',f,a)
def let(x,a,b): return ('let',x,a,b)
def tuple_(*a): return ('tuple',a)
def case(name,i,a): return ('case',name,i,a)
def ana(a,name,arms,other): return ('ana',a,name,arms,other)
def get(a,i): return ('get',a,n(i))
Z=n(0); O=n(1); T=n(2); EMPTY=lit(()); NONE=lit(('case','option',2,0,()))
def some(x): return case('option',1,x)
def order(a,b,lo,eq,hi,other=NONE): return ana(cmp(a,b),'order',[(0,lo),(1,eq),(2,hi)],other)
def match_stack(s,payload,body,empty): return ana(s,'option',[(0,empty),(1,(payload,body))],NONE)
def valid(a,b,body): return order(a,b,body,body,body)
def ifzero(a,z,nz): return order(a,Z,NONE,z,nz)
def v(*xs): return tuple(map(var,xs))

def defs_for(op):
    D={}
    def define(f,params,body): D[f]=(params.split(),body)
    x,y=v('x','y')
    if op in ('eq','lt','le','min','max'):
        arms={'eq':(Z,O,Z),'lt':(O,Z,Z),'le':(O,O,Z),'min':(x,x,y),'max':(y,x,x)}[op]
        define('main','x y',order(x,y,*map(some,arms)))
    elif op=='mask':
        i,p=v('i','p'); define('main','x',call('grow',x,O))
        define('grow','i p',ifzero(i,some(sub(p,O)),call('grow',sub(i,O),add(p,p))))
    elif op=='mul':
        m,a,p,s,r,acc,t=v('m','a','p','s','r','acc','t')
        # Smaller multiplier. 0 and 1 cases exit before building a ladder.
        define('main','x y',order(x,y,call('startmul',x,y),call('startmul',x,y),call('startmul',y,x)))
        define('startmul','m a',order(m,O,some(Z),some(a),call('grow',m,a,O,NONE)))
        # Grow until the next power exceeds m: skip storing the first overshoot.
        define('grow','m a p s',order(p,m,
             let('np',add(p,p),order(var('np'),m,call('grow',m,add(a,a),var('np'),some(tuple_(p,a,s))),
                                    call('grow',m,add(a,a),var('np'),some(tuple_(p,a,s))),
                                    call('take',m,p,a,s,Z))),
             some(a), NONE))
        # Equality at the first grow can return scaled multiplicand; equality during growth is also exact.
        # Descending stage includes current p,a. If p is below r, consume it and continue.
        def descend(rr,aa):
            return let('rr',rr,let('aa',aa,match_stack(s,'t',call('take',var('rr'),get(t,0),get(t,1),get(t,2),var('aa')),some(var('aa')))))
        define('take','r p a s acc',order(r,p,descend(r,acc),some(add(acc,a)),descend(sub(r,p),add(acc,a))))
    elif op in ('quotient','remainder','bit'):
        # quotient tracks dyadic weights; remainder needs only dyadic divisors.
        qmode=op=='quotient'
        if op=='bit':
            i,p=v('i','p'); define('main','x y',valid(x,y,call('bitgrow',x,y,O)))
            # 2^i > x implies zero immediately; no dependence on enormous i thereafter.
            define('bitgrow','x i p',order(p,x,ifzero(i,call('modstart',x,add(p,p),p),call('bitgrow',x,sub(i,O),add(p,p))),
                ifzero(i,some(O),some(Z)),some(Z)))
            m=v('m')[0];define('modstart','x y m',order(x,y,call('finish',x,m),some(Z),call('grow',x,y,NONE,m)))
            r,m=v('r','m');define('finish','r m',order(r,m,some(Z),some(O),some(O)))
        else:
            define('main','x y',order(y,O,NONE,valid(x,y,some(x) if qmode else some(Z)),order(x,y,some(Z) if qmode else some(x),some(O) if qmode else some(Z),call('grow',x,y,O,NONE) if qmode else call('grow',x,y,NONE))))
        p,s,q,r,w,t,m=v('p','s','q','r','w','t','m')
        if qmode:
            define('grow','x p w s',let('np',add(p,p),order(var('np'),x,
                call('grow',x,var('np'),add(w,w),some(tuple_(p,w,s))),some(add(w,w)),call('take',x,p,w,s,Z))))
            def descend(rr,qq):
                return let('rr',rr,let('qq',qq,match_stack(s,'t',call('take',var('rr'),get(t,0),get(t,1),get(t,2),var('qq')),some(var('qq')))))
            define('take','r p w s q',order(r,p,descend(r,q),some(add(q,w)),descend(sub(r,p),add(q,w))))
        else:
            ext=(m,) if op=='bit' else (); es=' m' if op=='bit' else ''
            finish=lambda val: call('finish',val,m) if op=='bit' else some(val)
            define('grow','x p s'+es,let('np',add(p,p),order(var('np'),x,
                call('grow',x,var('np'),some(tuple_(p,s)),*ext),finish(Z),call('take',x,p,s,*ext))))
            def descend(rr):
                return let('rr',rr,match_stack(s,'t',call('take',var('rr'),get(t,0),get(t,1),*ext),finish(var('rr'))))
            define('take','r p s'+es,order(r,p,descend(r),finish(Z),descend(sub(r,p))))
    else: raise ValueError(op)
    a=var('a')
    define('d','a',call('main',a) if op=='mask' else call('main',get(a,0),get(a,1)))
    return D

class Pool:
    def __init__(self):self.vals={};self.data={}
    def ref(self,x):
        if type(x)==int:
            if x<0: raise ValueError('not a natural')
            key=('n',x); form=x
        elif isinstance(x,(tuple,list)) and len(x)==5 and x[0]=='case':
            _,name,count,j,p=x; key=('c',name,count,j,self.ref(p)); form=['case',name,count,j,key[-1]]
        elif isinstance(x,(tuple,list)):
            key=('t',tuple(self.ref(y) for y in x)); form=['tuple',list(key[1])]
        else: raise TypeError(x)
        if key not in self.vals:
            lab='v'+str(len(self.vals));self.vals[key]=lab;self.data[lab]=form
        return self.vals[key]

class Builder:
    def __init__(self,pool,f,params):self.pool=pool;self.f=f;self.params=params;self.sites={};self.seq=0
    def write(self,e,env):
        i='s'+str(self.seq);self.seq+=1;tag=e[0]
        ch=lambda a:self.write(a,env)
        if tag=='lit': row=['literal',self.pool.ref(e[1])]
        elif tag=='var': row=['local',env[e[1]]]
        elif tag=='prim': row=['prim',e[1],[ch(e[2]),ch(e[3])]]
        elif tag=='get': row=['get',ch(e[1]),ch(e[2])]
        elif tag=='call': row=['call',e[1],[ch(a) for a in e[2]]]
        elif tag=='tuple': row=['tuple',[ch(a) for a in e[1]]]
        elif tag=='case': row=['case',e[1],e[2],ch(e[3])]
        elif tag=='let': row=['let',ch(e[2]),self.write(e[3],dict(env,**{e[1]:self.f+'.'+i}))]
        elif tag=='ana':
            subject=ch(e[1]); arms=[]
            for j,(num,body) in enumerate(e[3]):
                ee=env
                if len(body)==2 and isinstance(body[1],tuple) and body[0] not in ('lit','var'):
                    name,body=body;ee=dict(env,**{name:self.f+'.'+i+'.b'+str(j)})
                arms.append([num,self.write(body,ee)])
            row=['case_of',subject,e[2],arms,ch(e[4])]
        else: raise ValueError(e)
        self.sites[i]=row;return i
    def definition(self,body):
        root=self.write(body,{x:self.f+'.'+x for x in self.params});return {'parameters':self.params,'root':root,'sites':self.sites}

def document(op,args,label='case',W=1000000000,C=1000000000):
    assert len(args)==(1 if op=='mask' else 2)
    p=Pool(); input_=args[0] if op=='mask' else tuple(args); h=p.ref(input_)
    definitions={f:Builder(p,f,params).definition(body) for f,(params,body) in defs_for(op).items()}
    decls={}
    for value in p.data.values():
        if isinstance(value,list) and value[0]=='case' and value[1] not in ('option','order','truth'):
            assert value[1] not in decls or decls[value[1]]==value[2]
            decls[value[1]]=value[2]
    return {'batch':'E3-drawer-independent','start':label,'admissions':{'h':h},'offered':['h'],'builtin_pool':[],
        'pool':p.data,'declarations':[[k,v] for k,v in sorted(decls.items())],'grant':{'W':W,'C':C},
        'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':op,'schedule':'no-external-interruption','scope':'serial-root'},
        'program':{'definitions':definitions,'entry':'d'},'selection':['d','s0',1]}

def expected(op,args):
    if any(type(a)!=int or a<0 for a in args):return 'option.0(⟨⟩)'
    x=args[0]; y=args[-1];
    if op in ('quotient','remainder') and y==0:return 'option.0(⟨⟩)'
    val={'eq':lambda:int(x==y),'lt':lambda:int(x<y),'le':lambda:int(x<=y),'min':lambda:min(x,y),'max':lambda:max(x,y),'mul':lambda:x*y,'quotient':lambda:x//y,'remainder':lambda:x%y,'bit':lambda:(x>>y)&1,'mask':lambda:(1<<x)-1}[op]()
    return f'option.1({val})'

if __name__=='__main__':
    op=sys.argv[1]; args=json.loads(sys.argv[2]); label=sys.argv[3] if len(sys.argv)>3 else 'case'; print(json.dumps(document(op,args,label),ensure_ascii=False,separators=(',',':')))
