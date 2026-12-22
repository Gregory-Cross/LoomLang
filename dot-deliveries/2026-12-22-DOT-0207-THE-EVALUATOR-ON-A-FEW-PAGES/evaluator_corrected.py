"""Runnable copy of DEFINITION-FROZEN. Standard library, logical records only."""
import json

def bits(n):
    return max(1,n.bit_length())

def h(v):
    return bits(v) if type(v) is int else 1

def is_tuple(v):
    return isinstance(v,tuple) and v[0]=='t'

def subpair(a,b):
    return [x-y for x,y in zip(a,b)]

def plus(a,b):
    return [x+y for x,y in zip(a,b)]

def content(v):
    if type(v) is int: return v
    if is_tuple(v): return '⟨'+','.join(map(str,map(content,v[1])))+'⟩'
    return str(v[1])+'.'+str(v[2])+'('+str(content(v[3]))+')'

def js(v):
    return [js(x) for x in v] if isinstance(v,(tuple,list)) else v

EMPTY=('t',())
NONE=('c','option',0,EMPTY)
class Stop(Exception): pass
class Outside(Exception): pass

class Run:
    def __init__(self,d):
        self.d=d; self.defs=d['program']['definitions']; self.top=d['program']['entry']
        self.K=[d['grant'][x] for x in ('W','C')]
        self.K0=self.K[:];self.L=[];self.v={};self.next_activation=2
        self.assigned=set();self.H=[];self.sample=None;self.spent=[0,0];self.paid=0
        self.byval={};self.names={};self.counter=1
        self.selection=tuple(d['selection']);self.schedule=d['context']['schedule']
        self.end=None
        self._seed()
    def _seed(self):
        raw=self.d['pool']; memo={}; active=set()
        def decode(k):
            if k in memo:return memo[k]
            if k in active:raise Outside('cyclic catalogue')
            active.add(k); r=raw[k]
            if type(r) is int: v=r
            elif r[0]=='natural':
                assert len(r[2])==r[1] and r[2] and r[2][-1]=='1' or r[1]==1 and r[2]=='0'
                v=int(r[2][::-1],2)
            elif r[0]=='tuple':v=('t',tuple(decode(x) for x in r[1]))
            elif r[0]=='case':v=('c',r[1],r[3],decode(r[4]))
            else:raise Outside('catalogue kind')
            memo[k]=v;active.remove(k);return v
        for k in raw:decode(k)
        if len(set(memo.values())) != len(memo):raise Outside('duplicate content')
        roots=set(self.d.get('builtin_pool',[]))
        roots.update(self.d['admissions'][x] for x in self.d['offered'] if x in self.d['admissions'])
        for f in self.defs.values():
            roots.update(node[1] for node in f['sites'].values() if node[0]=='literal')
        def root(k):
            if memo[k] in self.byval:return
            r=raw[k]
            if isinstance(r,list):
                for child in r[1] if r[0]=='tuple' else [r[4]] if r[0]=='case' else []:root(child)
            self.byval[memo[k]]=('canonical','natural-zero') if memo[k]==0 else ('pool',k)
        for k in raw:
            if type(memo[k]) is int:root(k)
        for k in sorted(roots):root(k)
        self.catalogue=memo
        for v,n in [(EMPTY,'empty-tuple'),(NONE,'none')]:
            if v not in self.byval:self.byval[v]=('builtin',n)
        self.names={n:v for v,n in self.byval.items()}
    def name(self,v):
        return self.byval[v]
    def value(self,p):
        return self.names[p[0]]
    def form(self,v):
        if v in self.byval:return self.byval[v],True
        name=('formed',self.counter);self.counter+=1;self.byval[v]=name;self.names[name]=v
        return name,False
    def hook(self,loc,when):
        return isinstance(self.schedule,dict) and self.schedule['selection']==loc[:3] and self.schedule['after']==when
    def publish_stop(self,r,axis=None,hook=None,outstanding=None):
        end={'kind':'host-stop' if hook else 'cut','locus':r['locus'],
             'prefix':self.paid,'committed_pair':self.spent[:],
             'outstanding_at_stop':outstanding or [0,0]}
        if hook:end.update(after=hook,cause=self.schedule['cause'])
        else:end.update(axis=axis)
        r['stop']=end;r.update(post=self.K[:],cumulative=self.spent[:])
        self.end=end;self.L.append(r);raise Stop()
    def Q(self,d,o,alpha,kind,operands,quote,stage,assign=False,source=None,bounds=None,form=False,access=None):
        key=(d,o);self.v[key]=self.v.get(key,0)+1
        loc=[d,o,self.v[key],alpha]; k=self.K[:]
        row={'kind':'event','operation':kind,'locus':loc,'operands':js(operands),
             'source':source,'pre':k,'post':k[:],'requested':None,'deficits':None,'fragments':[],
             'holds':[],'releases':[],'debit':[0,0],'cumulative':self.spent[:],
             'pending':json.loads(json.dumps(self.H)),'access_obligations':[]}
        if self.hook(loc,'before-quote'):self.publish_stop(row,hook='before-quote')
        if assign:
            a=[p[1] for p in operands]
            if any(type(x) is not int or not 1<=x<=self.paid for x in a) or len(a)!=len(set(a)) or self.assigned.intersection(a):raise Outside('assignment obligation')
            row['assignments']=a;self.assigned.update(a)
        w,c=quote();row['requested']=[w,c];row['fragments'].append('Quote')
        if access:row['access_obligations']+=list(access('Quote'))
        row['fragments'].append('WorkCheck' if c is None or kind not in ('tuple','length') else 'PairCheck')
        dw=max(0,w-k[0])
        if c is None and dw:
            lo,hi,shape,term=bounds()
            dlo,dhi=max(0,lo-k[1]),max(0,hi-k[1])
            row['width_evidence']={'shape':shape,'S':[lo,hi],'D':[dlo,dhi],
              'min_D':dlo,'status':'sufficient' if dhi==0 else 'short' if dlo else 'undetermined',
              'exact_width':lo if lo==hi else None,'exact_deficit':dlo if dlo==dhi else None,
              'term':term,'C':k[1],'size_pass':False}
            row['deficits']=[dw,dlo if dlo==dhi else None]
            if lo==hi: row['requested']=[w,lo]
            self.publish_stop(row,'work')
        if c is None:
            row['fragments']+=['WorkHold','Size','ConstructionCheck']
            row['holds'].append([w,0])
            if access:row['access_obligations']+=list(access('Size'))
            # Mathematical measurement, no prior payload result on a work refusal.
            measured=stage()
            c=bits(measured);row['requested']=[w,c]
            row['measured_width']=c
            if k[1]<c:
                row['deficits']=[0,c-k[1]];row['fragments'].append('Release')
                row['releases'].append([w,0]);self.publish_stop(row,'construction')
            value=lambda:measured
        else:
            row['deficits']=[dw,max(0,c-k[1])]
            if dw or k[1]<c:self.publish_stop(row,'work' if dw else 'construction')
            value=stage
        q=[w,c]
        row['deficits']=[0,0];row['fragments'].append('FullHold');row['holds'].append(q)
        if self.hook(loc,'hold'):
            row['fragments']+=['HostStop','Release'];row['releases'].append(q)
            self.publish_stop(row,hook='hold',outstanding=q)
        if access:row['access_obligations']+=list(access('Stage'))
        effect=value()
        row['fragments']+=['Stage','Commit']
        if form:
            n,hit=self.form(effect);row['interned']=hit;row['result_name']=js(n)
            row['result']=js(effect)
        else:n=effect
        self.K=subpair(k,q);self.paid+=1;self.spent=plus(self.spent,q)
        row.update(debit=q,post=self.K[:],cumulative=self.spent[:],ordinal=self.paid)
        if not form:row['effect']=js(effect)
        if tuple(loc[:3])==self.selection:self.sample=[q,self.K[:]]
        if self.hook(loc,'commit'):self.publish_stop(row,hook='commit')
        self.L.append(row)
        return n,self.paid
    def entry(self):
        inp=self.name(self.catalogue[self.d['admissions'][self.d['offered'][0]]])
        f=self.defs[self.top]; env={self.top+'.'+f['parameters'][0]:inp}
        self.Q(self.top,'entry',1,'entry',[(inp,None)],lambda:(1,0),lambda:tuple(env.items()))
        return self.E(self.top,f['root'],1,env)
    def literal(self,d,o,a,e,n):
        return self.Q(d,o,a,'literal',[],lambda:(1,0),lambda:self.name(self.catalogue[n[1]]),source=n[1])
    def local(self,d,o,a,e,n):
        return self.Q(d,o,a,'local',[],lambda:(1,0),lambda:e[n[1]],source=n[1])
    def args(self,d,o,a,e,children):
        out=[];p={'definition':d,'occurrence':o,'activation':a,'completed':[],'position':0}
        self.H.append(p)
        try:
            for i,c in enumerate(children):
                p['position']=i;out.append(self.E(d,c,a,e));p['completed']=js(out)
        finally:self.H.pop()
        return out
    def call(self,d,o,a,e,n):
        ops=self.args(d,o,a,e,n[2]);target=n[1];f=self.defs[target]
        env=dict(zip((target+'.'+x for x in f['parameters']),(p[0] for p in ops)))
        _,origin=self.Q(d,o,a,'call',ops,lambda:(1,0),lambda:tuple(env.items()),assign=True,source=target)
        activation=self.next_activation;self.next_activation+=1
        p={'definition':d,'occurrence':o,'activation':a,'call_origin':origin,'callee':activation}
        self.H.append(p)
        try:r=self.E(target,f['root'],activation,env)
        finally:self.H.pop()
        return r[0],origin
    def let(self,d,o,a,e,n):
        p={'definition':d,'occurrence':o,'activation':a,'position':'initializer','completed':[]};self.H.append(p)
        try:
            x=self.E(d,n[1],a,e);b=d+'.'+o
            self.L.append({'kind':'let-extension','definition':d,'occurrence':o,'activation':a,'binder':b,'obtained':js(x),'available':self.K[:]})
            p.update(position='body',completed=js([x]))
            return self.E(d,n[2],a,{**e,b:x[0]})
        finally:self.H.pop()
    def tuple_(self,d,o,a,e,n):
        ops=self.args(d,o,a,e,n[1]);v=tuple(map(self.value,ops));j=len(v)
        return self.Q(d,o,a,'tuple',ops,lambda:(sum(map(h,v))+j+1,j+1),lambda:('t',v),form=True)
    def get(self,d,o,a,e,n):
        ops=self.args(d,o,a,e,n[1:]);t,i=map(self.value,ops)
        def select():
            return self.name(t[1][i] if is_tuple(t) and type(i) is int and i<len(t[1]) else NONE)
        def access(phase):
            if phase=='Quote':return ['headers']
            if phase=='Stage' and is_tuple(t) and type(i) is int:
                j=len(t[1]);return [] if j==0 or bits(i)>bits(j) else ['index-check']+(['slot'] if i<j else [])
            return []
        return self.Q(d,o,a,'get',ops,lambda:(h(t)+h(i)+1,0),select,access=access)
    def length(self,d,o,a,e,n):
        ops=self.args(d,o,a,e,n[1:]);t=self.value(ops[0])
        if not is_tuple(t):return self.Q(d,o,a,'length.wrong-kind',ops,lambda:(h(t)+1,0),lambda:self.name(NONE))
        j=len(t[1]);return self.Q(d,o,a,'length',ops,lambda:(1+bits(j),bits(j)),lambda:j,form=True)
    def add(self,d,o,a,ops,x,y):
        left,right=bits(x),bits(y);m=max(left,right);p=bits(2*(left+right+2));w=left+right+3*(m+1)+4*p
        lo,hi=(left+1,left+1) if left==right and left>=2 else (m,m+1)
        return self.Q(d,o,a,'add',ops,lambda:(w,None),lambda:x+y,form=True,bounds=lambda:(lo,hi,'points','max(0,bits(left+right)-C)'),access=arith_access)
    def sub(self,d,o,a,ops,x,y):
        left,right=bits(x),bits(y);m=max(left,right);p=bits(2*(left+right+2));w=left+right+left+4*p+2*(m+1)
        lo,hi,shape=(1,1,'points') if left<right else (1,max(1,left-1),'interval') if left==right else (1,left,'interval') if left==right+1 else (left-1,left,'points')
        return self.Q(d,o,a,'sub',ops,lambda:(w,None),lambda:max(0,x-y),form=True,bounds=lambda:(lo,hi,shape,'max(0,bits(max(left-right,0))-C)'),access=arith_access)
    def wrong_kind(self,d,o,a,op,ops,x,y):
        return self.Q(d,o,a,op+'.wrong-kind',ops,lambda:(h(x)+h(y)+1,0),lambda:self.name(NONE))
    def E(self,d,o,a,e):
        n=self.defs[d]['sites'][o];op=n[0]
        if op=='prim':
            ops=self.args(d,o,a,e,n[2]);x,y=map(self.value,ops)
            if n[1] not in ('add','sub'):raise Outside('primitive')
            return getattr(self,n[1])(d,o,a,ops,x,y) if type(x) is int and type(y) is int else self.wrong_kind(d,o,a,n[1],ops,x,y)
        if op not in ('literal','local','call','let','tuple','get','length'):raise Outside('form')
        return getattr(self,'tuple_' if op=='tuple' else op)(d,o,a,e,n)
    def run(self):
        try:
            obtained=self.entry()
            result=self.names[obtained[0]]
            self.end={'kind':'returned','value':js(result),'name':js(obtained[0]),'origin':obtained[1]}
            ordinary={'result':content(result)}
        except Stop:
            ordinary={'stop':{'cause':self.end['cause']} if self.end['kind']=='host-stop' else {'axis':self.end['axis']}}
        ordinary.update(public_actions=[],later_readable_state={})
        sample=self.sample or [[0,0],self.K[:]]
        return {'trace':self.L,'end':self.end,'paid':self.spent,'remaining':self.K,'ordinary':ordinary,
                'linked-exact':{**ordinary,'selected_debit':sample[0],'available':sample[1]}}
def arith_access(phase):
    return ['ordered operand headers'] if phase=='Quote' else ['ordered read-only size'] if phase=='Size' else ['ordered emission']

def pre_entry(d,observer,grounds):
    if len(grounds)>1:return {'diagnostic':{'count':len(grounds)},'trace':[]}
    if len(grounds)==1:return {'pre-entry':grounds[0],'observer':observer,'trace':[]}
    return None

def evaluate(d,observer='ordinary',grounds=()):
    refused=pre_entry(d,observer,grounds)
    return refused if refused is not None else Run(d).run()

def canonical(record):
    return json.dumps(record,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n'
