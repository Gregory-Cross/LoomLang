"""0184 independent exact, bounded paper replay. No author evaluator imports."""

from collections import Counter
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import sys

# Host recursion is not the physical frame metric. The replay has its own
# explicit limit of 256 Loom frames and 36,000 reached priced attempts;
# make room for several Python stack records per Loom frame.
sys.setrecursionlimit(8192)


def nat(v):
    return type(v) is int and v >= 0


def width(n):
    assert nat(n), n
    return max(1, n.bit_length())


def contrib(v):
    return width(v) if nat(v) else 1


EMPTY = ('tuple', ())
NONE = ('case', 'option', 2, 0, EMPTY)


def output(v):
    if nat(v):
        return v
    if v[0] == 'tuple':
        return {'tuple': [output(x) for x in v[1]]}
    assert v[0] == 'case'
    return {'case': [*v[1:4], output(v[4])]}


@dataclass(frozen=True)
class Got:
    value: object
    commit: object


@dataclass(frozen=True)
class Jump:
    values: tuple
    invocation: int
    witness: int


class Allowance(Exception):
    def __init__(self, event):
        self.event = event


class ScopeLimit(Exception):
    def __init__(self, label, depth=None):
        self.label, self.depth = label, depth


class Replay:
    def __init__(self, start, policy='branch-last', frame_limit=256, event_limit=36_000, mutation=None):
        if policy not in ('branch-last','let-only','all-self','all-last','all-self-or-last'):
            raise ValueError(policy)
        self.policy, self.frame_limit, self.event_limit, self.mutation = policy, frame_limit, event_limit, mutation
        self.start = start
        self.defs = start['program']['definitions']
        self.entry = start['program']['entry']
        self.bal = [start['grant']['W'],start['grant']['C']]
        assert all(nat(n) for n in self.bal)
        self.grant = tuple(self.bal)
        self.choices={'option':2, 'order':3, 'truth':2}
        own=start['declarations']
        for k,n in (own.items() if isinstance(own,dict) else own):
            assert k not in self.choices and nat(n) and n>0
            self.choices[k]=n

        assert len(self.defs[self.entry]['parameters'])==1
        for name,definition in self.defs.items():
            assert name and '.' not in name
            sites=definition['sites'];parameters=definition['parameters']
            assert len(parameters)==len(set(parameters)) and not set(parameters).intersection(sites)
            assert all(p and '.' not in p for p in (*parameters,*sites))
            seen=set()

            def walk(site, scope):
                assert site not in seen, ('shared occurrence',name,site)
                seen.add(site)
                tag,*xs=sites[site]
                if tag=='local':
                    assert len(xs)==1 and xs[0] in scope, (name,site,xs)
                    return
                if tag=='literal':
                    assert len(xs)==1 and xs[0] in start['pool']
                    return
                if tag=='let':
                    x,y=xs
                    walk(x,scope);walk(y,scope|{name+'.'+site});return
                if tag=='case_of':
                    x,ch,arms,y=xs
                    assert ch in self.choices
                    ords=[p for p,_ in arms]
                    assert len(ords)==len(set(ords)) and all(nat(p) and p<self.choices[ch] for p in ords)
                    assert y is not None or len(ords)==self.choices[ch]
                    walk(x,scope)
                    for i,(_,z) in enumerate(arms):walk(z,scope|{name+'.'+site+'.b'+str(i)})
                    if y is not None:walk(y,scope)
                    return
                if tag=='call':
                    target,xs=xs
                    assert xs and len(xs)==len(self.defs[target]['parameters'])
                elif tag=='case':
                    ch,k,x=xs
                    assert ch in self.choices and nat(k) and k<self.choices[ch]
                    xs=(x,)
                elif tag=='tuple':
                    xs,=xs
                elif tag=='prim':
                    op,xs=xs
                    assert op in ('add','sub','compare') and len(xs)==2
                elif tag in ('add','sub','compare','get'):
                    assert len(xs)==2
                else:
                    assert tag=='length' and len(xs)==1, tag
                for z in xs:walk(z,scope)

            walk(definition['root'],{name+'.'+p for p in parameters})
            assert seen==set(sites)

        if 'selection' in start:
            d,s,v=start['selection']
            assert nat(v) and v>0 and self.defs[d]['sites'][s][0] not in ('let','case_of')
        self.pool = {}
        visiting = set()

        def held_at(label):
            if label in self.pool:
                return self.pool[label]
            assert label not in visiting, 'cyclic catalogue'
            visiting.add(label)
            t = start['pool'][label]
            if nat(t):
                v=t
            elif t[0]=='natural':
                n,lsb=t[1:]
                assert len(lsb)==n and set(lsb)<=set('01') and (n==1 or lsb[-1]=='1')
                v=int(lsb[::-1], 2)
            elif t[0]=='tuple':
                v=('tuple',tuple(held_at(s) for s in t[1]))
            else:
                assert t[0]=='case' and self.choices[t[1]]==t[2] and 0<=t[3]<t[2], t
                v=('case',*t[1:4],held_at(t[4]))
            self.pool[label]=v
            visiting.remove(label)
            return v

        for label in start['pool']:
            held_at(label)
        assert len(set(self.pool.values()))==len(self.pool)
        self.known=set(v for v in self.pool.values() if nat(v))
        seeds=set(start.get('builtin_pool', []))
        offer,=start['offered']
        value_label=start['admissions'][offer]
        self.input=self.pool[value_label]
        seeds.add(value_label)
        for definition in self.defs.values():
            for e in definition['sites'].values():
                if e[0]=='literal':
                    seeds.add(e[1])
        def install(v):
            if v in self.known: return
            if not nat(v):
                for w in (v[1] if v[0]=='tuple' else (v[4],)):
                    install(w)
            self.known.add(v)
        for seed in seeds:
            install(self.pool[seed])
        self.known.update((EMPTY,NONE))
        self.events, self.structural = [], []
        self.visits = Counter()
        self.assigned = set()
        self.invocation = 1
        self.paid = 0
        self.max_frames = 0
        self.reused = 0
        self.formed = 0
        self.first_over64 = None
        self.by_op = Counter()
        self.frame_histogram = Counter()
        self.arm_history={}
        self.bad_assignments=0

    def reach(self, d,n,a):
        k = (d,n,a) if self.mutation=='reset-visits' else (d,n)
        self.visits[k]+=1
        return self.visits[k]

    def log_struct(self, tag,d,n,a,v, **kv):
        self.structural.append({'kind':tag,'site':[d,n], 'activation':a,'visit':v,**kv})

    def pay(self, kind,d,n,a,v,depth,w,c,value, *,inputs=(), stage=None, work_widths=None, forms=False):
        if len(self.events)>=self.event_limit:
            raise ScopeLimit('event-limit')
        e={'kind':kind,'site':[d,n],'activation':a,'visit':v,'depth':depth,
           'before':list(self.bal),'work':w,'origins':list(inputs)}
        self.events.append(e)
        if self.bal[0]<w:
            e.update(phase='work', ordinal=None, debit=[0,0], after=list(self.bal),
                     work_deficit=w-self.bal[0], construction=None if work_widths is not None and len(work_widths)>1 else c)
            if work_widths is None:
                e['construction_deficit']=[max(0,c-self.bal[1])]
            else:
                e['construction_deficit']=sorted({max(0,t-self.bal[1]) for t in work_widths})
                e['size_pass_reached']=False
            raise Allowance(e)
        if self.bal[1]<c:
            e.update(phase='construction', construction=c, ordinal=None, debit=[0,0], after=list(self.bal),
                     work_deficit=0, construction_deficit=[c-self.bal[1]])
            if work_widths is not None:
                e['size_pass_reached']=True
                e['released_work_hold']=w
            raise Allowance(e)
        self.bal[0]-=w; self.bal[1]-=c
        self.paid+=1
        self.by_op[kind]+=1
        if forms:
            e['formation_hit']=value in self.known
            if value not in self.known:
                self.formed+=1
                self.known.add(value)
        e.update(phase='commit', construction=c, ordinal=self.paid, debit=[w,c], after=list(self.bal))
        if stage is not None: e['stage']=stage
        return Got(value,self.paid)

    def invoke(self,d,parameters,a,depth):
        if depth>64 and self.first_over64 is None:
            self.first_over64={'depth':depth,'target':d,'root':self.defs[d]['root'],
                               'activation':a,'paid_prefix':self.paid}
        if depth>self.frame_limit:
            raise ScopeLimit('paper-frame-ceiling',depth)
        dd=self.defs[d]
        self.max_frames=max(depth,self.max_frames)
        while True:
            self.frame_histogram[depth]+=1
            assert len(dd['parameters'])==len(parameters)
            scope={d+'.'+p:v for p,v in zip(dd['parameters'],parameters)}
            out=self.eval(d,dd['root'],scope,a,depth,True)
            if not isinstance(out,Jump): return out
            parameters,a=out.values,out.invocation

    def eval(self,d,n,env,a,depth,tail=False):
        tag,*ls=self.defs[d]['sites'][n]
        v=self.reach(d,n,a)
        def get(site, current=env):
            r=self.eval(d,site,current,a,depth,False)
            assert isinstance(r,Got), (d,n,site)
            return r
        if tag in ('local','literal'):
            value=env[ls[0]] if tag=='local' else self.pool[ls[0]]
            r=self.pay(tag,d,n,a,v,depth,1,0,value)
            self.events[-1]['source']=ls[0]
            return r
        if tag=='let':
            r=get(ls[0]); binder=d+'.'+n
            self.log_struct('let-extension',d,n,a,v, origin=r.commit, binder=binder)
            if self.mutation=='discard-join' and self.defs[d]['sites'][ls[0]][0]=='case_of':return r
            return self.eval(d,ls[1],{**env,binder:r.value},a,depth,tail)
        if tag=='case_of':
            self.log_struct('analysis-enter',d,n,a,v)
            try:
                subject=get(ls[0]).value
            except Allowance:
                self.log_struct('analysis-subject-cut',d,n,a,v)
                raise
            keep=tail and self.policy!='let-only'
            if nat(subject) or subject[0]!='case' or (subject[1],subject[2]) != (ls[1],self.choices[ls[1]]):
                self.log_struct('analysis-select',d,n,a,v,arm='outside')
                return Got(NONE,None)
            for i, (j,s) in enumerate(ls[2]):
                if subject[3]==j:
                    b=d+'.'+n+'.b'+str(i)
                    self.log_struct('analysis-select',d,n,a,v,arm=i,binder=b)
                    k=(d,n); prev=self.arm_history.get(k);self.arm_history[k]=(j,subject[4])
                    value=prev[1] if self.mutation=='stale-branch' and ls[1]=='flip' and prev and prev[0]!=j else subject[4]
                    return self.eval(d,s,{**env,b:value},a,depth,keep)
            if ls[3] is None: raise ValueError('uncovered case')
            self.log_struct('analysis-select',d,n,a,v,arm='else')
            return self.eval(d,ls[3],env,a,depth,keep)
        if tag=='call':
            target,sites=ls
            candidate=tail and target==d
            stepwise=(self.mutation=='argument-overwrite' and candidate)
            original=dict(env)
            operands=[]
            for i,site in enumerate(sites):
                if self.mutation in ('overwrite-inner','overwrite-outer') and candidate and i==len(sites)-1 and operands:
                    if self.mutation=='overwrite-inner':
                        binders=[k for k in env if k.count('.')==2]
                        if binders:original[binders[-1]]=operands[0].value
                    else:
                        fs={d+'.'+s for s in self.defs[d]['parameters']}
                        binders=[k for k in env if k not in fs]
                        if binders:original[binders[0]]=operands[0].value
                r=get(site,original)
                operands.append(r)
                if stepwise:
                    x=self.defs[target]['parameters'][i]
                    original[d+'.'+x]=r.value
            w=tuple(x.commit for x in operands)
            assert all(type(p) is int and 1<=p<=self.paid for p in w), ('no paid supplying argument',d,n,v,w)
            assert len(set(w))==len(w) and self.assigned.isdisjoint(w), ('noninjective prepayment',d,n,v,w)
            self.assigned.update(w)
            vals=[x.value for x in operands]; wires=list(w)
            if candidate:
                for i,val in enumerate(tuple(vals)):
                    if val in vals[:i]:
                        if self.mutation=='drop-aliased-slot':vals[i]=env[d+'.'+self.defs[d]['parameters'][i]]
                        if self.mutation=='coalesce-witness':
                            wires[i]=wires[vals.index(val)];self.bad_assignments+=1
            vals=tuple(vals)
            ordinal=self.pay('call',d,n,a,v,depth,1,0,None,inputs=wires).commit
            self.events[-1].update(target=target,args=[output(u) for u in vals],logical_new_activation=self.invocation+1)
            self.invocation+=1
            if candidate or (target==d and self.policy in ('all-self','all-self-or-last')):
                if candidate:
                    self.reused+=1
                    return Jump(vals,a if self.mutation=='reuse-logical-activation' else self.invocation,ordinal)
                # Classify wrong frame claims without dropping semantic continuations.
                # This is only a deliberately impossible depth-accounting rival.
                ans=self.invoke(target,vals,self.invocation,depth)
            elif tail and self.policy in ('all-last','all-self-or-last'):
                ans=self.invoke(target,vals,self.invocation,depth)
            else:
                if self.mutation=='retarget-other' and tail and d in ('f','g') and target in ('f','g') and target!=d:
                    target=d
                ans=self.invoke(target,vals,self.invocation,depth+1)
            return Got(ans.value,ordinal)
        if tag=='tuple':
            z=[get(x) for x in ls[0]]
            zs=tuple(r.value for r in z)
            return self.pay(tag,d,n,a,v,depth,sum(contrib(x) for x in zs)+len(zs)+1,len(zs)+1,
                            ('tuple',zs),inputs=[r.commit for r in z],forms=True)
        if tag=='case':
            choice,no,x=ls
            b=get(x)
            return self.pay(tag,d,n,a,v,depth,contrib(b.value)+2,2,
                            ('case',choice,self.choices[choice],no,b.value),inputs=[b.commit],forms=True)
        if tag in ('get','length'):
            z=[get(x) for x in ls];p=z[0].value
            tup=not nat(p) and p[0]=='tuple'
            if tag=='get':
                q=z[1].value
                val=p[1][q] if tup and nat(q) and q<len(p[1]) else NONE
                return self.pay(tag,d,n,a,v,depth,1+contrib(p)+contrib(q),0,val,inputs=[r.commit for r in z])
            ans=len(p[1]) if tup else NONE
            return self.pay(tag,d,n,a,v,depth,1+(width(ans) if tup else contrib(p)),width(ans) if tup else 0,
                            ans,inputs=[z[0].commit],forms=tup)
        if tag=='prim': op, ss=ls
        elif tag in ('add','sub','compare'): op,ss=tag,ls
        else: raise ValueError(f'unsupported written form {tag}')
        l,r=map(get,ss);x,y=l.value,r.value
        if not nat(x) or not nat(y):
            return self.pay(op,d,n,a,v,depth,1+contrib(x)+contrib(y),0,NONE,inputs=[l.commit,r.commit])
        u,b=width(x), width(y);m=max(u,b);p=width(2*(u+b+2));ws=None
        if op=='compare':
            value=('case','order',3,1 if x==y else (0 if x<y else 2), EMPTY)
            w,c=u+b+4+4*p+(2*u if u==b else 0),2
        elif op=='add':
            value=x+y;w,c=u+b+3*(m+1)+4*p,width(value)
            ws=(m+1,) if u==b and u>=2 else (m,m+1)
        elif op=='sub':
            value=max(x-y,0);w,c=u+b+u+4*p+2*(m+1),width(value)
            ws=(1,) if u<b else tuple(range(1,max(1,u-1)+1)) if u==b else tuple(range(1,u+1)) if u==b+1 else (u-1,u)
        else: raise ValueError(f'unsupported prim {op}')
        return self.pay(op,d,n,a,v,depth,w,c,value,inputs=[l.commit,r.commit],work_widths=ws,forms=True)

    def run(self, trace=False):
        d=self.entry
        self.max_frames=1
        cut=None
        try:
            self.pay('top',d,'[entry]',1,1,1,1,0,self.input)
            value=output(self.invoke(d,(self.input,),1,1).value)
            status='returned'
        except Allowance as e:
            value=None;status='allowance-stop';cut=e.event
        except ScopeLimit as e:
            value=None;status='CAPPED';cut={'cause':e.label,'attempted_depth':e.depth}
        q=self.start.get('selection')
        selected=next((e for e in self.events if q==[*e['site'],e['visit']] and e['ordinal'] is not None),None)
        sample={'debit':selected['debit'] if selected else [0,0], 'available':selected['after'] if selected else list(self.bal)}
        if status=='CAPPED':sample=None
        res={'status':status,'answer':value,'cut':cut,'paid':self.paid,'reached_priced':len(self.events),
             'used':[g-k for g,k in zip(self.grant,self.bal)],'remaining':list(self.bal),'sample':sample,
             'peak':self.max_frames,'activations':self.invocation,'tail_reuses':self.reused,
             'first_over64':self.first_over64,'selected_event':None if selected is None else
             dict(ordinal=selected['ordinal'],activation=selected['activation'],
                  debit=selected['debit'],available=selected['after']),
             'formed':self.formed,'assignments':len(self.assigned),'charged_kinds':dict(self.by_op),
             'bad_assignments':self.bad_assignments,
             'dispatch_reaches':sum(self.visits.values()),
             'structure':dict(Counter(x['kind'] for x in self.structural)),
             'modeled_records': len(self.events)+len(self.structural)+(status!='CAPPED')}
        if trace: res.update(events=self.events,structure_history=self.structural)
        return res


def pairs(xs):
    d={}
    for k,v in xs:
        assert k not in d, ('duplicate document key', k)
        d[k]=v
    return d


def read_document(path):
    d=Path(path).read_bytes()
    return json.loads(d.decode('utf-8'),object_pairs_hook=pairs),hashlib.sha256(d).hexdigest(),len(d)


def encode(data):
    return json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':'))


def main(argv):
    for s in argv:
        doc,h,n=read_document(s)
        result={'file':s,'sha256':h,'bytes':n,
                'branch_last':Replay(doc).run(),'let_only':Replay(doc,'let-only').run()}
        print(encode(result))


if __name__=='__main__': main(sys.argv[1:])
