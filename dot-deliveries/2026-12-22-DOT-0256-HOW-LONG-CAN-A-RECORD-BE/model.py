"""Bounded healthy semantic/record-shape desk transcription, not a compiler import."""
import json, hashlib, pathlib, sys
from collections import Counter, defaultdict
from dataclasses import dataclass
P=pathlib.Path(__file__).parent
src=P.parent/'inputs'
def encode(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def length(x):
    return len(encode(x))
def bits(x): return max(1,x.bit_length())
def pair(w,c): return [w,c]
def delta(pair,cost): return [pair[0]-cost[0],pair[1]-cost[1]]
@dataclass(frozen=True)
class N:
    op:str
    name:str
    children:tuple=()
    value:object=None
    definition:str='main'
    @property
    def loc(self): return dict(definition=self.definition,occurrence=self.name,site=self.definition+'.'+self.name)

# Values are abstract canonical contents, not memory or runtime identities.
EMPTY=('tuple',())
NONE=('case','option',0,EMPTY)
def kind(v): return 'natural' if isinstance(v,int) else v[0]
def arity(v): return 0 if kind(v)=='natural' else len(v[1]) if kind(v)=='tuple' else 1
def width(v): return bits(v) if kind(v)=='natural' else 1
def content_text(v):
    if kind(v)=='natural': return str(v)
    if kind(v)=='tuple': return '⟨'+','.join(content_text(x) for x in v[1])+'⟩'
    return v[1]+'.'+str(v[2])+'('+content_text(v[3])+')'
def tag(v): return dict(alternative=v[2],choice=v[1],count={'option':2,'order':3,'truth':2}[v[1]]) 
def header(v):
    if kind(v)=='case': return dict(**tag(v),kind='case')
    if kind(v)=='tuple': return dict(arity=arity(v),kind='tuple')
    return dict(kind='natural')
@dataclass
class Ticket:
    v:object
    r:object
    origin:dict
    # Bound origins for local reads from lets/branches are supplied separately.

class Model:
    def __init__(self,idx,root,case,inp,grant):
        self.idx=idx; self.root=root; self.case=case; self.inp=inp
        self.initial=list(grant);self.spent=[0,0];self.prefix=0;self.activation=1
        self.lines=[];self.groups=[]; self.forms=Counter(); self.totals=Counter(); self.visits=Counter();self.names={0:['canonical','natural-zero'],EMPTY:['builtin','empty-tuple'],NONE:['builtin','none']}
        self.formed=0;self.pending=[];self.sample=[0,0]
        self.observer='ordinary' if idx%2==0 else 'linked-exact'
        self.batch='desk';self.start='s'+str(idx)
        self.ctx=dict(admission='admit',admission_map='map',admitted_input=self.ref(inp),build='ordinary-desk',
                      canonical_zero=['canonical','natural-zero'],choices={'option':2,'order':3,'truth':2},
                      descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),
                      entry='main',export='b',grant={'C':grant[1],'W':grant[0]},
                      meaning_manifest=dict(head_coverage={},possible_effects=[]),
                      offered=['input'],program='calc',schedule='no-external-interruption',
                      scope='serial-root',selection=['main','entry',1])
        self.env={}
    def ref(self,v):
        if v not in self.names:
            self.names[v]='v'+str(v) if isinstance(v,int) else 'p'+str(len(self.names))
        return self.names[v]
    def form(self,v):
        # Rooted/canonical references are re-used if content is already known.
        hit=v in self.names
        self.formed+=1
        if not hit:
            self.names[v]=['formed',self.formed]
        return self.ref(v),hit
    def available(self,spent=None): return delta(self.initial,self.spent if spent is None else spent)
    def emit(self,obj,group):
        self.lines.append(obj);self.groups.append(group);self.forms[group]+=1;self.totals[group]+=length(obj)+1
    def paid(self,n,ordinal,act,visit): return dict(activation=act,commit_ordinal=ordinal,**n.loc,visit=visit)
    def supplier(self,t):
        return {'origin' if 'origin' in t.origin else 'paid_event':t.origin}
    def completed(self,n,t,pos,primitive):
        d=dict(**self.supplier(t),position=pos,reference=t.r)
        if primitive:d['site']=n.loc
        return d
    def contrib(self,args,ts):
        return [dict(access='argument-contribution',contribution=width(t.v),phase='OperandObtained',position=j+1,reference=t.r) for j,t in enumerate(ts)]
    def pending_lists(self):
        ans={'pending_arguments':[]}
        for n,act,child,got in self.pending:
            group='pending_arguments' if n.op=='call' else 'pending_construction' if n.op in ('tuple','case') else 'pending_primitives'
            d=dict(activation=act,child=child.name,
                   completed=[self.completed(nn,t,i+1,n.op!='call') for i,(nn,t) in enumerate(got)])
            if group=='pending_construction': d['contribution_reads']=self.contrib(n.children,[t for _,t in got])
            d.update(definition=n.definition,occurrence=n.name,position=len(got)+1,site=n.loc['site'])
            if n.op=='call':d['target']='f'
            else:d['event']=n.op
            ans.setdefault(group,[]).append(d)
        return ans
    def headers(self,ts,measured=False):
        a=[]
        for i,t in enumerate(ts,1):
            d=dict(access='operand-header',contribution=width(t.v),kind=kind(t.v),phase='Quote',position=i,reference=t.r)
            if measured:d['arity']=arity(t.v)
            if kind(t.v)=='natural':d['width']=width(t.v)
            a.append(d)
        return a
    def digit(self,t,position,i,sweep=False):
        d=dict(digit=(t.v>>i)&1,index=i,position=position,reference=t.r)
        if sweep:d['sweep']='compare'
        return d
    def success(self,n,act,ts,result,cost,route,source=None,call_arg=None,kind_variant=''):
        self.visits[(n.definition,n.name)]+=1;visit=self.visits[(n.definition,n.name)]
        ordinal=self.prefix+1
        iscall=n.op=='call';entry=n.op=='entry'
        oa=(self.activation+1 if iscall else 1) if entry or iscall else act
        pe=self.paid(n,ordinal,act if not entry else 1,visit)
        v=result
        hit=False
        if route in ('arithmetic','forming','ordered','measured'): rr,hit=self.form(v)
        else: rr=self.ref(v)
        t=Ticket(v,rr,pe)
        paired=route in ('forming','ordered','measured')
        x=ts[0] if ts else None; y=ts[1] if len(ts)>1 else None
        after=[a+b for a,b in zip(self.spent,cost)]
        reads=[];q={};prim=None
        if route=='arithmetic':
            a,b=width(x.v),width(y.v);m=max(a,b);p=bits(2*(a+b+2));R=m+1 if n.op=='add' else a
            q['natural_'+n.op+'_price']=dict(R=R,T=4*p,left_width=a,m=m,p=p,right_width=b,work=cost[0])
            q['operand_headers']=self.headers(ts)
            for j in range(m):
                if j<a:reads.append(self.digit(x,1,j))
                if j<b:reads.append(self.digit(y,2,j))
            pub=dict(accesses=[dict(access='natural-payload',phase='Stage',position=i+1,reference=u.r) for i,u in enumerate(ts)],binary_digits=bin(v)[2:],interned=hit,natural=v,reference=rr,width=width(v))
            prim=dict(position_check='unreached',result_source=dict(kind='constructed-sum' if n.op=='add' else 'constructed-difference',reference=rr),route='natural-'+n.op)
        elif route=='ordered':
            a,b=width(x.v),width(y.v);m=max(a,b);p=bits(2*(a+b+2));q['b8_price']=dict(R=3,T=4*p,a=a,alpha=a+b,b=b,gamma=1+2*m if a==b else 1,m=m,p=p,route='natural-compare')
            q['operand_headers']=self.headers(ts)
            first=None
            if a==b:
                for j in reversed(range(a)):
                    reads.extend([self.digit(x,1,j,True),self.digit(y,2,j,True)])
                    if (x.v>>j)&1 != (y.v>>j)&1: first=j;break
            witness=dict(digit_reads=reads)
            witness.update(dict(first_difference=first,method='digits') if a==b else dict(method='width',widths=[a,b]))
            pub=dict(construction=2,header=header(v),interned=hit,order_witness=witness,
                     payload_source=dict(kind='admitted-empty-tuple',reference=self.ref(EMPTY)),reference=rr,slots=[self.ref(EMPTY)])
            prim=dict(result_source=dict(kind='order-case',reference=rr),route='natural-compare')
        elif route=='forming':
            q.update(arity=len(ts),contribution_reads=self.contrib(n.children,ts))
            pub=dict(header=header(v),interned=hit,reference=rr,slots=[u.r for u in ts])
        elif route in ('in-range','out-of-range','measured','wrong-kind'):
            q['operand_headers']=self.headers(ts,route=='measured')
            if n.op in ('add','sub','compare'):
                sums=[width(u.v) for u in ts]
                info=dict(R=0,T=0,alpha=sum(sums),contributions=sums,gamma=1,route='wrong-kind')
                q['b8_price' if n.op=='compare' else 'wrong_kind_'+n.op+'_price']=info
                pub=dict(construction=0,reference=rr)
                prim=dict(position_check='unreached',result_source=dict(kind='admitted-none',reference=rr),route='wrong-kind')
            else:
                rs='field-slot' if route=='in-range' else 'arity' if route=='measured' else 'admitted-none'
                pub=dict(accesses=[])
                if route=='in-range':
                    pub['accesses']=[dict(access='field-slot',index=y.v,obtained_reference=rr,phase='Stage',position=1,reference=x.r)]
                if route=='measured':pub.update(arity=arity(x.v),interned=hit)
                pub.update(reference=rr,result_source=dict(kind=rs,reference=rr),
                           route={'measured':'tuple'}.get(route,route))
                if route=='measured':pub['width']=width(v)
        elif entry or iscall:
            pub=dict(activation=oa,bindings=[dict(binder='main.z' if entry else 'f.x',bound_by_commit=ordinal,reference=(rr if entry else ts[0].r))],
                     definition='main' if entry else 'f')
        else:pub=dict(reference=rr)
        if iscall:
            q['prepayment']=[self.completed(n.children[0],ts[0],1,False)]
        q.update(phase='Quote',requested=[cost[0],None] if route=='arithmetic' else list(cost))
        if paired: checks=[dict(construction_affordable=True,phase='PairCheck',work_affordable=True)]
        else: checks=[dict(affordable=True,phase='WorkCheck')]
        if route=='arithmetic':
            hold=dict(pair=[cost[0],0],phase='WorkHold',unreserved=self.available([after[0],self.spent[1]]))
            checks += [hold,dict(construction=cost[1],digit_reads=reads,phase='SizePass'),
                       dict(pair=cost,phase='FullHold',replaces=[cost[0],0],unreserved=self.available(after))]
        else:checks += [dict(pair=cost,phase='FullHold',unreserved=self.available(after))]
        if route in ('in-range','out-of-range'):
            tested=arity(x.v)>0 and width(y.v)<=bits(arity(x.v))
            checks += [dict(accesses=[dict(access='index-value',phase='PositionCheck',position=2,reference=y.r,value=y.v)] if tested else [],
                            arity=arity(x.v),in_range=route=='in-range',index=y.r,phase='PositionCheck',tuple=x.r)]
        fragments=[q]+checks+[dict(pub,phase='Stage'),dict(debit=cost,paid_event=pe,phase='Commit',publication=pub)]
        if source is None:
            if entry:source=dict(binder='main.z',handle='input',reference=rr)
            elif iscall:source=dict(child_sites=[z.name for z in n.children],formals=['f.x'],target='f')
            elif n.op=='literal':source=dict(literal=self.ref(v) if v!=0 else 'zero',reference=rr)
            else:
                source=dict(operands=[self.completed(nn,u,i+1,True) for i,(nn,u) in enumerate(zip(n.children,ts))])
                if n.op=='case':source=dict(**tag(v),**source)
        row=dict(activation=None if entry else act,attempted_debit=cost,balances_before=self.available(),batch=self.batch,
                 committed_pair=after,committed_prefix_after=ordinal,committed_prefix_before=self.prefix,debit_attempted=True,deficits=[0,0],
                 definition=n.definition,event=n.op,event_debit=cost,fragments=fragments,held_account=[],holds_consumed=[cost],
                 holds_reached=[[cost[0],0],cost] if route=='arithmetic' else [cost],holds_released=[],initial=self.initial,
                 kind='private-event',latest_debit=cost,observer=self.observer,occurrence=n.name,outstanding=[0,0],**self.pending_lists(),phase='Commit')
        if prim is not None:row['primitive']=prim
        row.update(request_prefix=[],requested=cost,settled=self.available(after),site=n.loc['site'],source=source,start=self.start,start_context=self.ctx,
                   terminal=dict(commit=pe),trail_prefix=[],visit=visit)
        assert min(self.available(after))>=0
        self.emit(row,n.op+kind_variant);self.prefix=ordinal;self.spent=after
        if entry:self.sample=cost;self.sample_available=self.available()
        return t
    def evaluate(self,n,act=1,env=None):
        if env is None:env=self.env
        op=n.op
        if op=='literal':return self.success(n,act,[],n.value,[1,0],'plain')
        if op=='local':
            t,binder,details=env[n.value]
            return self.success(n,act,[],t.v,[1,0],'plain',dict(binder=binder,reference=t.r,**details))
        if op=='let':
            init=self.evaluate(n.children[0],act,env);bound=self.prefix
            d=dict(activation=act,available=self.available(),batch=self.batch,binder=n.loc['site'],bound_at_prefix=bound,
                   committed_prefix=bound,definition=n.definition,kind='private-structure',let_site=n.loc,observer=self.observer,
                   occurrence=n.name,reference=init.r,site=n.loc['site'],start=self.start,start_context=self.ctx,transition='let-extension')
            d['initializer_'+next(iter(self.supplier(init)))]=init.origin
            self.emit(d,'let-extension');new=dict(env);new[n.name]=(init,n.loc['site'],dict(activation=act,bound_at_prefix=bound,initializer_paid_event=init.origin,let_site=n.loc))
            return self.evaluate(n.children[1],act,new)
        if op=='analysis':
            visit=1;before=self.prefix;subject=n.children[0]
            d=dict(activation=act,available=self.available(),batch=self.batch,choice=['order',3],committed_prefix=self.prefix,definition=n.definition,
                   kind='private-structure',observer=self.observer,occurrence=n.name,site=n.loc['site'],start=self.start,start_context=self.ctx,
                   subject_prefix_before=before,subject_site=subject.loc,transition='analysis-enter',visit=visit)
            self.emit(d,'analysis-enter')
            t=self.evaluate(subject,act,env);new=dict(d,available=self.available(),committed_prefix=self.prefix,transition='analysis-select')
            new.update(accesses=[dict(access='subject-header',phase='AnalysisSelection',reference=t.r)],subject_header=header(t.v),subject_origin=t.origin,subject_reference=t.r)
            if kind(t.v)=='case' and t.v[1]=='order':
                arms,otherwise=n.value
                alt=t.v[2]
                if alt not in arms:
                    assert otherwise
                    branch=n.children[-1]
                    new['selection']=dict(body=branch.loc,kind='else')
                    self.emit(new,'analysis-select');return self.evaluate(branch,act,env)
                k=arms.index(alt)
                branch=n.children[k+1];z=Ticket(t.v[3],self.ref(t.v[3]),t.origin)
                new['accesses'].append(dict(access='payload-reference',obtained_reference=z.r,phase='AnalysisSelection',reference=t.r))
                binding=dict(activation=act,analysis_site=n.loc,analysis_visit=visit,binder=n.loc['site']+'.b'+str(k),bound_at_prefix=self.prefix,branch_position=k,reference=z.r,subject_origin=t.origin,subject_reference=t.r)
                new['selection']=dict(binding=binding,body=branch.loc,kind='branch',position=k)
                self.emit(new,'analysis-select')
                newenv=dict(env);newenv['arm']=(z,binding['binder'],{a:b for a,b in binding.items() if a not in ('binder','reference')})
                return self.evaluate(branch,act,newenv)
            new['selection']=dict(kind='Q-CaseNone',reference=self.ref(NONE))
            self.emit(new,'analysis-select');return Ticket(NONE,self.ref(NONE),dict(activation=act,**n.loc,origin='Q-CaseNone',visit=visit))
        got=[]
        for child in n.children:
            self.pending.append((n,act,child,got.copy()))
            z=self.evaluate(child,act,env);self.pending.pop();got.append((child,z))
        ts=[t for _,t in got];vs=[t.v for t in ts]
        a=width(vs[0]) if vs else 0;b=width(vs[1]) if len(vs)>1 else 0
        tagkind=''
        if op=='call':
            cu=self.success(n,act,ts,vs[0],[1,0],'plain')
            self.activation+=1
            out=N('local','return',value='x',definition='f')
            return self.evaluate(out,self.activation,{'x':(ts[0],'f.x',dict(bound_by_commit=self.prefix))})
        if op in ('add','sub','compare'):
            if any(kind(v)!='natural' for v in vs):
                v=NONE;cost=[a+b+1,0];route='wrong-kind';tagkind='-wrong'
            else:
                m=max(a,b);p=bits(2*(a+b+2))
                if op=='compare':
                    v=('case','order',int(vs[0]>=vs[1])+int(vs[0]>vs[1]),EMPTY)
                    cost=[a+b+3+4*p+1+(2*m if a==b else 0),2];route='ordered';tagkind='-same' if a==b else '-different'
                else:
                    v=vs[0]+vs[1] if op=='add' else max(0,vs[0]-vs[1])
                    cost=[a+b+(m+1 if op=='add' else a)+4*p+2*(m+1),bits(v)];route='arithmetic'
        elif op in ('tuple','case'):
            v=('tuple',tuple(vs)) if op=='tuple' else ('case','order',1,vs[0]);cost=[sum(map(width,vs))+len(vs)+1,len(vs)+1];route='forming'
        elif op=='length':
            if kind(vs[0])=='tuple':v=arity(vs[0]);cost=[1+bits(v),bits(v)];route='measured'
            else:v=NONE;cost=[a+1,0];route='wrong-kind';tagkind='-wrong'
        elif op=='get':
            if kind(vs[0])!='tuple' or kind(vs[1])!='natural':v=NONE;route='wrong-kind'
            elif vs[1]<arity(vs[0]):v=vs[0][1][vs[1]];route='in-range'
            else:v=NONE;route='out-of-range'
            cost=[a+b+1,0];tagkind='-'+route
        else:raise AssertionError(op)
        return self.success(n,act,ts,v,cost,route,kind_variant=tagkind)
    def project(self,t):
        accesses=[]
        def walk(v):
            ref=self.ref(v)
            if kind(v)=='natural':
                accesses.append(dict(access='natural-payload',observer=self.observer,phase='Projection',reference=ref));return
            accesses.append(dict(access='construction-header',observer=self.observer,phase='Projection',reference=ref))
            children=v[1] if kind(v)=='tuple' else (v[3],)
            for i,x in enumerate(children,1):
                accesses.append(dict(access='construction-slot',observer=self.observer,obtained_reference=self.ref(x),phase='Projection',position=i,reference=ref))
                walk(x)
        walk(t.v);projection=dict(later_readable_state={},public_actions=[],result=t.v if kind(t.v)=='natural' else content_text(t.v))
        if self.observer=='linked-exact':projection.update(available=self.sample_available,selected_debit=self.sample)
        self.emit(dict(batch=self.batch,kind='public-projection',observer=self.observer,private_projection_accesses=accesses,projection=projection,start=self.start),'projection')
        return len(accesses)
    def run(self):
        e=N('entry','entry');t=self.success(e,1,[],self.inp,[1,0],'plain')
        self.env['z']=(t,'main.z',dict(bound_by_commit=1))
        v=self.evaluate(self.root);accesses=self.project(v)
        return v,accesses
def expr(family,i):
    x=i%16+1;y=(i*7)%19+1
    X=N('literal','x',value=x);Y=N('literal','y',value=y)
    tup=('tuple',(x,y))
    T=N('literal','t',value=tup)
    if family=='local':return N('local','root',value='z'),x
    if family=='literal':return N('literal','root',value=y),y
    if family=='call':return N('call','root',(X,)),x
    if family=='let':return N('let','root',(X,N('local','body',value='root'))),x
    if family in ('add','sub'):
        if i%2:return N(family,'root',(T,Y)),NONE
        return N(family,'root',(X,Y)),x+y if family=='add' else max(0,x-y)
    if family=='compare-same':
        y=x if i%3==0 else (1<<(bits(x)-1))
        return N('compare','root',(X,N('literal','y',value=y))),('case','order',1 if x==y else 2,EMPTY)
    if family=='compare-different':
        return N('compare','root',(X,N('literal','y',value=32))),('case','order',0,EMPTY)
    if family=='compare-wrong':return N('compare','root',(T,Y)),NONE
    if family=='tuple':
        n=i%4+1;children=tuple(N('literal','q'+str(j),value=(i+j)%20+1) for j in range(n))
        return N('tuple','root',children),('tuple',tuple(c.value for c in children))
    if family=='case':return N('case','root',(X,)),('case','order',1,x)
    if family=='get-in':return N('get','root',(T,N('literal','index',value=i%2))),tup[1][i%2]
    if family=='get-out':return N('get','root',(T,N('literal','index',value=3))),NONE
    if family=='get-wrong':return N('get','root',(X,Y)),NONE
    if family=='length':return N('length','root',(T,)),2
    if family=='length-wrong':return N('length','root',(X,)),NONE
    if family=='analysis-branch':
        selected=N('literal','subject',value=('case','order',1 if i%2==0 else 2,x))
        return N('analysis','root',(selected,N('local','armbody',value='arm'),Y),value=((1,),True)),x if i%2==0 else y
    if family=='analysis-none':
        return N('analysis','root',(X,N('literal','arm0',value=1),N('literal','arm1',value=2),N('literal','arm2',value=3)),value=((0,1,2),False)),NONE
    raise AssertionError(family)

def seed(m,n):
    if n.op=='literal':
        def add(v):
            if kind(v)=='tuple':
                for x in v[1]:add(x)
            elif kind(v)=='case':add(v[3])
            m.ref(v)
        add(n.value)
    for c in n.children:seed(m,c)

def sites(n):
    ret=[n]
    for c in n.children:ret+=sites(c)
    if n.op=='call':ret.append(N('local','return',value='x',definition='f'))
    return ret

def max_static_paid(n):
    # For this finite acyclic panel, upper bound each written occurrence once.
    return 1+sum(z.op not in ('analysis','let') for z in sites(n))


def projection_shape_from_text(root,construction,inp):
    # Count width of natural text conservatively; every produced word is
    # covered by construction. For input/pool literals count actual text.
    def val(v):
        if kind(v)=='natural':return (1,len(str(v)))
        children=v[1] if kind(v)=='tuple' else (v[3],)
        shapes=[val(x) for x in children]
        chars=(6+max(0,len(children)-1) if kind(v)=='tuple' else len(v[1])+3+len(str(v[2])))
        return (1+len(children)+sum(a for a,c in shapes),chars+sum(c for a,c in shapes))
    def mx(*sh):return max(a for a,c in sh),max(c for a,c in sh)
    none=val(NONE)
    def fold(n,env):
        if n.op=='local':return env[n.value]
        if n.op=='literal':return val(n.value)
        if n.op=='call':return fold(n.children[0],env)
        if n.op=='let':return fold(n.children[1],dict(env,**{n.name:fold(n.children[0],env)}))
        if n.op=='analysis':
            # All alternatives are available, but only one selected; payload
            # shape is dominated by whole subject shape.
            newenv=dict(env,arm=fold(n.children[0],env))
            return mx(none,*(fold(ch,newenv) for ch in n.children[1:]))
        children=[fold(c,env) for c in n.children]
        if n.op=='tuple':return 1+len(children)+sum(a for a,c in children),6+max(0,len(children)-1)+sum(c for a,c in children)
        if n.op=='case':return 2+children[0][0],10+children[0][1]
        if n.op=='compare':return mx(none,val(('case','order',2,EMPTY)))
        if n.op in ('add','sub','length'):return mx(none,(1,max(1,construction)))
        if n.op=='get':return mx(none,children[0])
        raise AssertionError(n.op)
    return fold(root,{'z':val(inp)})

def exact_line_cap_fixture(m):
    # Refinement for a one-local body only. Fields entirely static:
    # scalar is the offered constant, context, binder, names, and known tariff;
    # the counter bounds are 1,2; no pending ancestors, structures or digit logs.
    # Independent constants below computed by source-schema length algebra in
    # bounds.py and applied there, not inferred from observed record size.
    from bounds import local_fixture_cap
    return local_fixture_cap(m.ctx,m.initial,m.inp,m.ref(m.inp),m.batch,m.start,m.observer)

def main():
    from bounds import Envelope,selective_bound,route_bound
    families=('local','literal','call','let','add','sub','compare-same','compare-different','compare-wrong','tuple','case','get-in','get-out','get-wrong','length','length-wrong','analysis-branch','analysis-none')
    tallies=defaultdict(list);groupcounts=Counter();groupbytes=Counter();line_ratios=defaultdict(list);cross=[];refined=[]
    results=[]
    for fi,fam in enumerate(families):
        for i in range(36):
            index=36*fi+i;root,expected=expr(fam,i);inp=i%16+1
            # Give only small ordinary budgets.
            grant=[128,64]
            m=Model(index,root,fam,inp,grant);seed(m,root);ctx_size=length(m.ctx)
            if fam=='local':expected=inp
            t,acc=m.run();assert t.v==expected,(fam,i)
            # A text-derived envelope: exact max static paid count; no recursion.
            ns=sites(root);leaf=sum(z.op=='let' for z in ns);analysis=sum(z.op=='analysis' for z in ns)
            U=max_static_paid(root);frames=2 if fam=='call' else 1
            max_path=max(len(ns),1)
            aritymax=max([1,*(len(z.children) for z in ns),4])
            assert aritymax<=4
            # All pooled names/metadata and constructed site names in this simple panel
            # have at most 40 UTF-8 bytes; this is a static declared maximum.
            e=Envelope(raw_name=40,grant_digits=3,raw_number_digits=3,choice_count=3,
                       count_digits=1,arity=aritymax,frame_count=frames,ancestors=max_path,
                       work=grant[0],construction=grant[1],paid=U,structural=leaf+2*analysis)
            total=sum(m.totals.values())
            coarse=e.run_bound()
            count_pro,chars_pro=projection_shape_from_text(root,grant[1],inp)
            assert acc<=count_pro and len(content_text(t.v).encode())<=chars_pro
            shape_upper=e.projection_shape_bound(count_pro,chars_pro)
            bound=e.run_bound(shape_upper)
            # In this known ASCII, finite acyclic abstract syntax family, the
            # following smaller scalar bounds derive from static text and grant.
            # 32 quoted bytes covers all names/cause labels incl built-in names.
            # 8 decimal digits covers quote, counters, arity and formed values
            # from grant <=128, initial natural widths <=6, C=64, slots<=4.
            ee=Envelope(raw_name=40,grant_digits=3,raw_number_digits=3,choice_count=3,
                       count_digits=1,arity=aritymax,frame_count=frames,ancestors=max_path,
                       work=grant[0],construction=grant[1],paid=U,structural=leaf+2*analysis,
                       escaped_max=34,scalar_digits=8,context_bytes=ctx_size)
            counts=Counter({('entry',1):1})
            for z in ns:
                if z.op not in ('let','analysis'):counts[(z.op,len(z.children))]+=1
            reads=any(o in ('add','sub','compare') for o,j in counts)
            ar=any(o in ('add','sub') for o,j in counts)
            fine=selective_bound(ee,counts,reads,ar,ee.projection_shape_bound(count_pro,chars_pro))
            assert total<=fine,(fam,total,fine)
            for group,row in zip(m.groups,m.lines):
                nbytes=len(encode(row))+1
                if row['kind']=='private-event':
                    op=row['event'];source=row['source']
                    j=(1 if op=='entry' else len(source.get('child_sites',())) if op=='call' else len(source.get('operands',())))
                    cap=route_bound(ee,op,j)
                    if op in ('add','sub','compare'):cap+=4*ee.W*(ee.digit_item+1)
                    if op in ('add','sub'):cap+=4*ee.C
                    cap=min(cap,ee.cap)
                elif row['kind']=='private-structure':cap=min(ee.structural_line,ee.cap)
                else:cap=min(ee.projection_shape_bound(count_pro,chars_pro),ee.cap)
                assert nbytes<=cap,(group,nbytes,cap)
                line_ratios[group].append((nbytes,cap))
            assert m.prefix<=U and total<=bound and acc<=e.walk_accesses
            # independently checked sum over byte encodings; each emitted line LF.
            assert total==sum(len(encode(row)+b'\n') for row in m.lines)
            tallies[fam].append((total,bound,coarse,fine,m.prefix,acc))
            groupcounts+=m.forms;groupbytes+=m.totals
            results.append(dict(family=fam,index=i,observer=m.observer,paid=m.prefix,work=m.spent[0],construction=m.spent[1],records=len(m.lines),bytes=total,upper=bound,coarse_upper=coarse,selective_upper=fine,accesses=acc,answer=content_text(t.v)))
            if fam=='local':
                b=exact_line_cap_fixture(m);assert total<=b,(total,b)
                refined.append((total,b))
    out=dict(programs=len(results),total_bytes=sum(r['bytes'] for r in results),
             total_records=sum(r['records'] for r in results),
             total_paid=sum(r['paid'] for r in results),
             families={k:dict(count=len(v),max_ratio=max(a/b for a,b,_,_,_,_ in v),max_selective_ratio=max(a/f for a,_,_,f,_,_ in v),max_coarse_ratio=max(a/c for a,_,c,_,_,_ in v),minimum_bytes=min(a for a,b,_,_,_,_ in v),maximum_bytes=max(a for a,b,_,_,_,_ in v),maximum_bound=max(b for a,b,_,_,_,_ in v)) for k,v in tallies.items()},
             groupcounts=groupcounts,groupbytes=groupbytes,line_ratios={k:dict(count=len(v),max_ratio=max(n/c for n,c in v),min_bytes=min(n for n,c in v),max_bytes=max(n for n,c in v)) for k,v in line_ratios.items()},local_refinement=dict(count=len(refined),max_ratio=max(a/b for a,b in refined),min_ratio=min(a/b for a,b in refined)),results=results)
    (P/'MODEL.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='results'},indent=2))
if __name__=='__main__':
    main()
