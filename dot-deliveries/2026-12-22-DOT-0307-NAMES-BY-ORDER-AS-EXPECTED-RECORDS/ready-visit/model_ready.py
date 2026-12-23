"""Small E3 content/paid-prefix model, two name policies. No installed evaluator."""
from collections import Counter
from pathlib import Path
import json
from dataclasses import dataclass
P=Path(__file__).parent
def bits(n):return max(1,n.bit_length())
def ref(name):return {'ref':list(name)}
def width(v):return bits(v[1]) if v[0]=='n' else 1
class Stop(Exception):
    def __init__(self,end):self.end=end
@dataclass
class Owned:
    node:int
    origin:object
    paid:object
@dataclass
class Jump:
    args:list
    paid:int
class Machine:
    def __init__(self,d,mode):
        self.d=d;self.mode=mode;self.pool=d['pool'];self.defs=d['program']['definitions'];self.choices={'option':2,'order':3,'truth':2,**dict(d['declarations'])}
        self.nodes={};self.refs={};self.index={};self.counter=1;self.next_node=0;self.pool_nodes={};self.constant={};self.rows=[]
        self.act=0;self.visits=Counter();self.paid=0;self.balance=[d['grant']['W'],d['grant']['C']];self.depth=0;self.peak=0
        self.roots=[];self.assigned=set()
        for label,v in self.pool.items():
            if isinstance(v,int):self.seed(label)
        labels=[self.d['admissions'][self.d['offered'][0]],*self.d['builtin_pool']]
        for f in self.defs.values():
            for n in f['sites'].values():
                if n[0]=='literal': labels.append(n[1])
        for l in labels:self.seed(l)
        empty=('t',());none=('c','option',2,0,empty)
        for value,lab in [(empty,'empty-tuple'),(none,'none')]:
            found=next((i for i in self.nodes if self.content(i)==value),None)
            if found is None:
                child=() if lab=='empty-tuple' else (self.constant['empty-tuple'],)
                found=self.new_node(value,child,('builtin',lab));self.index[self.key(value,child)]=self.nodes[found][2]
                self.roots.append(found)
            self.constant[lab]=found
    def name(self,id):return ref(self.nodes[id][2])
    def key(self,value,children):
        return (value[0],value[1]) if value[0]=='n' else ('t',tuple(self.nodes[x][2] for x in children)) if value[0]=='t' else (*value[:4],self.nodes[children[0]][2])
    def content(self,i):return self.nodes[i][0]
    def read(self,o):return self.content(o.node)
    def new_node(self,v,ch,name):
        self.next_node+=1;i=self.next_node
        self.nodes[i]=(v,tuple(ch),name);self.refs[i]=1
        for a in ch:self.retain(a)
        self.peak=max(self.peak,len(self.nodes));return i
    def retain(self,i):self.refs[i]+=1;return i
    def drop(self,i):
        self.refs[i]-=1
        if self.refs[i]==0:
            _,ch,_=self.nodes.pop(i);del self.refs[i]
            for a in reversed(ch):self.drop(a)
    def seed(self,label):
        if label in self.pool_nodes:return self.pool_nodes[label]
        n=self.pool[label];ch=()
        if isinstance(n,int):v=('n',n)
        elif n[0]=='tuple':
            ch=tuple(self.seed(q) for q in n[1]);v=('t',tuple(self.content(q) for q in ch))
        elif n[0]=='case':
            ch=(self.seed(n[4]),);v=('c',n[1],n[2],n[3],self.content(ch[0]))
        else:raise AssertionError('model subset')
        name=('canonical','natural-zero') if v==('n',0) else ('pool',label)
        key=self.key(v,ch);assert key not in self.index
        i=self.new_node(v,ch,name);self.index[key]=name;self.pool_nodes[label]=i;self.roots.append(i);return i
    def structure(self,**kwargs):self.rows.append({'kind':'structure',**kwargs})
    def formation(self,v,ch):
        k=self.key(v,ch);old=self.index.get(k);hit=old is not None
        if self.mode=='old':
            if not hit:old=('formed',self.counter);self.counter+=1;self.index[k]=old
            name=old
        else:name=('formed',self.counter);self.counter+=1
        i=self.new_node(v,ch,name)
        # Only old retains content-index formed history. Fresh retains initial seed keys only.
        form={'kind':'natural','value':v[1]} if v[0]=='n' else {'kind':'tuple','fields':[self.name(x) for x in ch]} if v[0]=='t' else {'kind':'case','choice':v[1],'count':v[2],'ordinal':v[3],'payload':self.name(ch[0])}
        return i,form,hit
    def pay(self,f,s,a,visit,row,args=(),price=(1,0),select=None,form=None,arithmetic=None):
        assert len(self.rows)<500
        self.visits[(f,s)]+=1;visit=self.visits[(f,s)]
        e={'kind':'event','loc':[f,s,visit],'activation':a,'row':row,'operands':[self.name(x.node) for x in args],'origins':[x.origin for x in args],'suppliers':[x.paid for x in args],'pre':list(self.balance),'prefix':self.paid,'debit':[0,0]}
        schedule=self.d['context']['schedule'];after=schedule['after'] if isinstance(schedule,dict) and schedule['selection']==e['loc'] else None
        def terminal(reason):
            self.rows.append(e);raise Stop(reason)
        if after=='before-quote':
            e.update({'row':row,'terminal':'host-stop','phase':'before-quote','remaining':list(self.balance)})
            terminal({'host-stop':'before-quote','loc':e['loc']})
        # B04 paper premise: distinct supplying payments at each written call position
        if row=='call.ordinary':
            ids=[x.paid for x in args];assert None not in ids and len(set(ids))==len(ids) and not (set(ids)&self.assigned)
            self.assigned.update(ids);e['assigned']=ids
        w,c=price
        if arithmetic:
            x,y=(self.read(z) for z in args);aa=bits(x[1]);bb=bits(y[1]);m=max(aa,bb)
            if self.balance[0]<w:
                if arithmetic=='add':S=[aa+1,aa+1] if aa==bb and aa>=2 else [m,m+1]
                else:S=[1,1] if aa<bb else [1,max(1,aa-1)] if aa==bb else [1,aa] if aa==bb+1 else [aa-1,aa]
                e.update({'requested':[w,{'inclusive_width_interval':S}], 'deficit':[max(0,w-self.balance[0]),[max(0,k-self.balance[1]) for k in S]],'terminal':'work-cut','remaining':list(self.balance),'phase':'header-check'})
                terminal({'allowance':'work','loc':e['loc']})
            z=x[1]+y[1] if arithmetic=='add' else max(x[1]-y[1],0)
            c=bits(z);form=(('n',z),())
        e['requested']=[w,c];deficit=[max(0,w-self.balance[0]),max(0,c-self.balance[1])];e['deficit']=deficit
        if any(deficit):
            axis='work' if deficit[0] else 'construction';e.update({'terminal':axis+'-cut','remaining':list(self.balance),'phase':'size-check' if arithmetic else 'pair-check'})
            terminal({'allowance':axis,'loc':e['loc']})
        if after=='hold':
            e.update({'terminal':'host-stop','phase':'hold','held':[w,c],'released':[w,c],'remaining':list(self.balance)})
            terminal({'host-stop':'hold','loc':e['loc']})
        self.paid+=1;self.balance[0]-=w;self.balance[1]-=c
        e.update({'terminal':'commit','commit':self.paid,'debit':[w,c],'remaining':list(self.balance)})
        i=None
        if form is not None:
            i,v,hit=self.formation(*form);e['formation']=v
            if self.mode=='old':e['interned']=hit
        elif select is not None:i=self.retain(select)
        if i is not None:e['result']=self.name(i)
        self.rows.append(e)
        if after=='commit':
            e['host-stop']='commit'
            if i is not None:self.drop(i)
            raise Stop({'host-stop':'commit','loc':e['loc']})
        return Owned(i,['commit',self.paid],self.paid) if i is not None else self.paid
    def eval(self,f,s,a,env,tail=False):
        n=self.defs[f]['sites'][s];tag=n[0];v=None
        if tag in ('let','case_of'):
            self.visits[(f,s)]+=1;v=self.visits[(f,s)]
        loc=[f,s,v]
        if tag=='local':return self.pay(f,s,a,v,'local.read',select=env[n[1]].node)
        if tag=='literal':return self.pay(f,s,a,v,'literal.read',select=self.pool_nodes[n[1]])
        if tag=='let':
            x=self.eval(f,n[1],a,env)
            self.structure(type='let-extension',loc=loc,activation=a,binder=f+'.'+s,value=self.name(x.node),origin=x.origin)
            try:return self.eval(f,n[2],a,{**env,f+'.'+s:x},tail)
            finally:self.drop(x.node)
        if tag=='case_of':
            self.structure(type='analysis-enter',loc=loc,activation=a)
            try:x=self.eval(f,n[1],a,env)
            except Stop as err:self.structure(type='analysis-subject-cut',loc=loc,activation=a,reason=err.end);raise
            c=self.read(x)
            if c[0]!='c' or c[1]!=n[2]:
                self.structure(type='analysis-select',loc=loc,activation=a,subject=self.name(x.node),origin=x.origin,arm='outside')
                self.drop(x.node)
                return Owned(self.retain(self.constant['none']),['analysis-none',loc,a],x.paid)
            for k,(j,body) in enumerate(n[3]):
                if j==c[3]:
                    b=self.retain(self.nodes[x.node][1][0]);self.structure(type='analysis-select',loc=loc,activation=a,subject=self.name(x.node),origin=x.origin,arm=k,payload=self.name(b));self.drop(x.node)
                    try:return self.eval(f,body,a,{**env,f+'.'+s+'.b'+str(k):Owned(b,x.origin,x.paid)},tail)
                    finally:self.drop(b)
            self.structure(type='analysis-select',loc=loc,activation=a,subject=self.name(x.node),origin=x.origin,arm='else');self.drop(x.node);return self.eval(f,n[4],a,env,tail)
        children=n[1] if tag=='tuple' else [n[3]] if tag=='case' else n[2] if tag in ('call','prim') else n[1:] if tag in ('length','get') else []
        args=[]
        try:
            for c in children:args.append(self.eval(f,c,a,env))
            ids=tuple(o.node for o in args);vs=list(map(self.read,args));hs=list(map(width,vs))
            if tag=='tuple':return self.pay(f,s,a,v,'tuple.form',args,(sum(hs)+len(vs)+1,len(vs)+1),form=(('t',tuple(vs)),ids))
            if tag=='case':return self.pay(f,s,a,v,'case.form',args,(hs[0]+2,2),form=(('c',n[1],self.choices[n[1]],n[2],vs[0]),ids))
            if tag=='prim':
                op=n[1]
                if any(x[0]!='n' for x in vs):return self.pay(f,s,a,v,op+'.wrong-kind',args,(sum(hs)+1,0),select=self.constant['none'])
                x,y=(z[1] for z in vs);aa,bb=hs;m=max(hs);p=bits(2*(aa+bb+2))
                if op=='add':return self.pay(f,s,a,v,'add.natural',args,(aa+bb+3*(m+1)+4*p,None),arithmetic='add')
                if op=='sub':return self.pay(f,s,a,v,'sub.natural',args,(aa+bb+aa+2*(m+1)+4*p,None),arithmetic='sub')
                j=0 if x<y else 1 if x==y else 2;i=self.constant['empty-tuple']
                return self.pay(f,s,a,v,'compare.same-width' if aa==bb else 'compare.different-width',args,(aa+bb+4+4*p+(2*m if aa==bb else 0),2),form=(('c','order',3,j,self.content(i)),(i,)))
            if tag=='length':
                if vs[0][0]=='t':
                    j=len(vs[0][1]);return self.pay(f,s,a,v,'length.tuple',args,(1+bits(j),bits(j)),form=(('n',j),()))
                return self.pay(f,s,a,v,'length.wrong-kind',args,(hs[0]+1,0),select=self.constant['none'])
            if tag=='get':
                inside=vs[0][0]=='t' and vs[1][0]=='n' and vs[1][1]<len(vs[0][1]);ordinary=vs[0][0]=='t' and vs[1][0]=='n'
                if inside:return self.pay(f,s,a,v,'get.inside',args,(2+hs[1],0),select=self.nodes[ids[0]][1][vs[1][1]])
                return self.pay(f,s,a,v,'get.outside' if ordinary else 'get.wrong-kind',args,(sum(hs)+1,0),select=self.constant['none'])
            if tag=='call':
                paid=self.pay(f,s,a,v,'call.ordinary',args)
                loc=self.rows[-1]['loc']
                if tail and n[1]==f:
                    self.structure(type='jump',loc=loc,activation=a,paid=paid,arguments=[self.name(x.node) for x in args])
                    out=Jump(args,paid);args=[];return out
                out=self.invoke(n[1],args,paid)
                return Owned(out.node,out.origin,paid)
            raise AssertionError(tag)
        finally:
            for x in reversed(args):self.drop(x.node)
    def match(self,p,i,bindings):
        if p[0]=='var':bindings[p[1]]=i;return True
        v=self.content(i)
        if v[0]!='c' or v[1]!=p[1] or v[3]!=p[2]:return False
        child=self.nodes[i][1][0]
        if not p[3]:return self.content(child)==('t',())
        return self.match(p[3][0],child,bindings)
    def invoke(self,f,args,caller):
        # caller retains incoming argument holders; callee's logical binding uses them.
        self.depth+=1;assert self.depth<=12
        transferred=None;creator=caller
        try:
            while True:
                self.act+=1;a=self.act;d=self.defs[f]
                self.structure(type='invoke',definition=f,activation=a,caller=caller,args=[self.name(x.node) for x in args])
                if 'root' in d:env={f+'.'+p:o for p,o in zip(d['parameters'],args)};root=d['root']
                else:
                    env=None
                    for k,rule in enumerate(d['rules']):
                        bind={};ok=all(self.match(p,x.node,bind) for p,x in zip(rule['patterns'],args))
                        self.structure(type='head',definition=f,activation=a,rule=k,match=ok)
                        if ok:
                            env={f+'.r'+str(k)+'.'+p:Owned(i,['rule',a,k,p],caller) for p,i in bind.items()};root=rule['body'];break
                    if env is None:raise Stop({'failure':f,'arguments':[self.name(x.node) for x in args],'contents':[self.read(x) for x in args]})
                out=self.eval(f,root,a,env,True)
                if isinstance(out,Jump):
                    if transferred is not None:
                        for x in reversed(transferred):self.drop(x.node)
                    transferred=out.args;args=out.args;caller=out.paid;continue
                self.structure(type='return',definition=f,activation=a,caller=creator,value=self.name(out.node),origin=out.origin)
                return out
        finally:
            if transferred is not None:
                for x in reversed(transferred):self.drop(x.node)
            self.depth-=1
    def run(self):
        inp=self.pool_nodes[self.d['admissions'][self.d['offered'][0]]];r=None
        try:
            arg=self.pay('main','entry',1,1,'top.entry',select=inp)
            try:r=self.invoke('main',[arg],1)
            finally:self.drop(arg.node)
            ending={'result':self.name(r.node),'contents':self.read(r)}
        except Stop as err:ending=err.end
        finally:
            if r:self.drop(r.node)
        # All temporary backing nodes must have died; pool roots remain.
        assert set(self.nodes)==set(self.roots),(set(self.nodes)-set(self.roots),self.d['start'])
        assert self.paid<=200
        sample=next(([r['debit'],r['remaining']] for r in self.rows if r['kind']=='event' and r['loc']==self.d['selection'] and r['terminal']=='commit'),[[0,0],self.balance])
        return {'start':self.d['start'],'rows':self.rows,'end':ending,'available':self.balance,'selected':sample,'committed':self.paid,'next_ordinal':self.counter}, {'peak_backings':self.peak,'durable_keys':len(self.index),'seed_count':len(self.roots)}
