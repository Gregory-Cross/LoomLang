"""Bounded A3b paper machine. No compiler/old meter import."""
import argparse
from collections import Counter
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import sys

# Host recursion includes expression traversal and is not the modeled frame count.
sys.setrecursionlimit(10000)
INHERITS = {'let-body', 'selected', 'else'}
CAP_FRAMES = 220
CAP_EVENTS = 100000
CAP_REACH = 200000
CAP_SLOTS = 20000
FALSE_POSITIVE = {
    'INIT_LAST':'let-init', 'SUBJECT_LAST':'subject',
    'TUPLE_LAST':'field', 'PAYLOAD_LAST':'payload',
    'ARG_LAST':'argument', 'PRIMITIVE_LAST':'primitive',
    'GET_LAST':'get', 'LENGTH_LAST':'length',
}
VALUE_FAULTS = {
    'WRITE_ARGUMENTS_IN_PLACE', 'OVERWRITE_INNER_BRANCH',
    'OVERWRITE_OUTER_BINDER', 'STALE_ALTERNATING_BRANCH',
    'DROP_ALIASED_ARGUMENT', 'DISCARD_PENDING_LET',
    'DUPLICATE_ARGUMENT_WITNESS', 'VISITS_PER_ACTIVATION',
    'REUSE_LOGICAL_ACTIVATION', 'RELEASE_OLD_BEFORE_ARGUMENTS',
    'LEAK_OLD_SLOTS', 'REUSE_OTHER_AS_SELF',
}
POLICIES = {'lets-only','NO_BRANCH','NO_ELSE','NO_LET','NO_NESTED',
            'NO_ROOT','ANY_CHOSEN_LAST','REUSE_OTHER',
            *FALSE_POSITIVE, *VALUE_FAULTS}

def nat(x):
    return type(x) is int and x >= 0

def bits(n):
    return max(1, n.bit_length())

def pairs_no_dupes(pairs):
    d = {}
    for k,v in pairs:
        if k in d:
            raise ValueError('duplicate object member')
        d[k] = v
    return d

def read_doc(path):
    return json.loads(Path(path).read_bytes(), object_pairs_hook=pairs_no_dupes)

def quote_num(op,a,b):
    m = max(a,b)
    p = bits(2*(a+b+2))
    if op == 'compare': return a+b+4+4*p+(2*a if a==b else 0)
    if op == 'add': return a+b+3*(m+1)+4*p
    if op == 'sub': return a+b+a+4*p+2*(m+1)
    raise ValueError(op)

def size_interval(op,a,b):
    if op == 'add':
        m=max(a,b)
        return (m+1,m+1) if a == b and a >= 2 else (m,m+1)
    if a < b: return (1,1)
    if a == b: return (1,max(1,a-1))
    if a == b+1: return (1,a)
    return (a-1,a)

def ordered_json(row):
    return (json.dumps(row,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode('utf-8')

@dataclass(frozen=True)
class Bound:
    ref: int
    owner: int
    name: str
    origin_event: int | None

class Stop(Exception):
    def __init__(self,item):
        self.item=item

class Scope(Exception):
    def __init__(self,item):
        self.item=item

@dataclass(frozen=True)
class Tail:
    values: tuple
    suppliers: tuple
    logical: int
    lease: int
    call_id: int
    action: str

class Run:
    def __init__(self,d,fault='baseline',cap=CAP_FRAMES,record=False):
        if fault!='baseline' and fault not in POLICIES: raise ValueError(fault)
        self.doc=d
        self.defs=d['program']['definitions']
        self.entry=d['program']['entry']
        self.selection=tuple(d['selection'])
        self.target_grant=tuple(d['grant'][x] for x in ('W','C'))
        self.w,self.c=self.target_grant
        self.fault=fault
        self.cap=cap
        self.keep_rows=record
        self.rows=[]
        self.records=Counter()
        self.h=hashlib.sha256()
        self.byte_count=0
        self.phases=Counter()
        self.kinds=Counter()
        self.by_kind={}
        self.visits=Counter()
        self.site_reaches=0
        self.paid=0
        self.formed_misses=0
        self.frames=0
        self.max_site=None
        self.first_over64=None
        self.frame_reuses=Counter()
        self.logical_next=0
        self.lease_next=0
        self.subjects=Counter()
        self.relayed={}
        self.assigned=set()
        self.bad_assignments=0
        self.assign_count=0
        self.active={}
        self.peak_active=0
        self.released=0
        self.early_reads=0
        self.transfer_hash=hashlib.sha256()
        self.selected=None
        self.last_local_origin=None
        self.history={}
        self.guard_document()
        self.store=[]
        self.intern={}
        self.root_catalogue={}
        self.reading_catalogue=set()
        self.none=self.value('c',('option',0,self.value('t',())))
        for name in d['pool']:
            if nat(d['pool'][name]):
                self.install(name)
        self.arg=self.install(d['admissions'][d['offered'][0]])
        for fn in self.defs.values():
            for op,*args in fn['sites'].values():
                if op=='literal': self.install(args[0])

    def guard_document(self):
        d=self.doc
        if d['context']['descriptors']['profile']!='a3b-pair' or d['context']['schedule']!='no-external-interruption':
            raise ValueError('outside modeled profile or schedule')
        if any(k in d for k in ('guard_mode','admission_mode','rule_mode')) or not d['offered'] or len(d['offered'])!=1 or d['builtin_pool']:
            raise ValueError('outside offered shape')
        if len(self.defs[self.entry]['parameters'])!=1 or not all(nat(n) for n in self.target_grant):
            raise ValueError('entry or grant shape')
        defnames=set(self.defs)
        self.choices={'option':2,'order':3,'truth':2}
        for k,n in d['declarations'].items():
            if k in self.choices or not nat(n) or not n:
                raise ValueError('ambiguous or empty choice')
            self.choices[k]=n
        if len(self.selection)!=3 or self.selection[0] not in defnames or not nat(self.selection[2]) or not self.selection[2]:
            raise ValueError('selected site or visit')
        if self.defs[self.selection[0]]['sites'][self.selection[1]][0] in ('let','case_of'):
            raise ValueError('structural site is not purchasable')
        for f,defn in self.defs.items():
            seen=set()
            def walk(n,scope):
                if n in seen: raise ValueError('occurrence graph is not the supplied tree subset')
                seen.add(n)
                op,*a=defn['sites'][n]
                if op=='local':
                    if a[0] not in scope: raise ValueError('local lacks unique bound name')
                elif op=='literal':
                    if a[0] not in d['pool']: raise ValueError('unresolved literal')
                elif op=='call':
                    if not a[1] or len(a[1])!=len(self.defs[a[0]]['parameters']): raise ValueError('bad call arity')
                    for x in a[1]: walk(x,scope)
                elif op=='let':
                    walk(a[0],scope); walk(a[1],scope|{f+'.'+n})
                elif op=='case_of':
                    walk(a[0],scope)
                    ix=[i for i,_ in a[2]]
                    if len(set(ix))!=len(ix) or any(not nat(i) or i>=self.choices[a[1]] for i in ix):
                        raise ValueError('bad branch map')
                    if a[3] is None and len(ix)!=self.choices[a[1]]: raise ValueError('noncovering branch')
                    for j,(_,body) in enumerate(a[2]): walk(body,scope|{f+'.'+n+'.b'+str(j)})
                    if a[3] is not None: walk(a[3],scope)
                elif op=='case':
                    if not nat(a[1]) or a[1]>=self.choices[a[0]]: raise ValueError('bad case ordinal')
                    walk(a[2],scope)
                elif op=='tuple':
                    for x in a[0]: walk(x,scope)
                elif op=='get':
                    for x in a: walk(x,scope)
                elif op=='length':
                    walk(a[0],scope)
                elif op=='prim':
                    if a[0] not in ('add','sub','compare') or len(a[1])!=2: raise ValueError('row not modeled')
                    for x in a[1]: walk(x,scope)
                else: raise ValueError('unexpected operation: '+op)
            if set(defn) != {'parameters','root','sites'} or len(set(defn['parameters']))!=len(defn['parameters']) or set(defn['parameters']) & set(defn['sites']):
                raise ValueError('outside plain distinct-site definition')
            walk(defn['root'],{f+'.'+p for p in defn['parameters']})
            if seen!=set(defn['sites']): raise ValueError('unreached written occurrence')
    def value(self,kind,x):
        key=(kind,x)
        if key not in self.intern:
            self.intern[key]=len(self.store)
            self.store.append(key)
        return self.intern[key]
    def install(self,name):
        if name in self.root_catalogue: return self.root_catalogue[name]
        if name in self.reading_catalogue: raise ValueError('cyclic pool')
        self.reading_catalogue.add(name)
        raw=self.doc['pool'][name]
        if nat(raw): out=self.value('n',raw)
        elif raw[0]=='tuple': out=self.value('t',tuple(self.install(x) for x in raw[1]))
        elif raw[0]=='case' and self.choices[raw[1]]==raw[2] and nat(raw[3]) and raw[3]<raw[2]:
            out=self.value('c',(raw[1],raw[3],self.install(raw[4])))
        else: raise ValueError('unsupported pool entry')
        self.root_catalogue[name]=out
        self.reading_catalogue.remove(name)
        return out
    def render(self,ref):
        k,s=self.store[ref]
        if k=='n': return s
        if k=='t': return [self.render(v) for v in s]
        return {'choice':s[0],'number':s[1],'payload':self.render(s[2])}
    def contrib(self,ref):
        k,s=self.store[ref]
        return bits(s) if k=='n' else 1
    def record(self,kind,**data):
        item=dict(record=kind,**data)
        blob=ordered_json(item)
        self.records[kind]+=1
        self.h.update(blob)
        self.byte_count+=len(blob)
        if self.keep_rows:self.rows.append(item)
    def note_structure(self,name,d,n,act,seen,**data):
        self.record('private-structure',op=name,site=[d,n],visit=seen,activation=act,**data)
    def visit(self,d,n,act):
        self.site_reaches+=1
        if self.site_reaches>CAP_REACH: raise Scope({'kind':'reach-cap','site':[d,n]})
        key=(d,n,act) if self.fault=='VISITS_PER_ACTIVATION' else (d,n)
        self.visits[key]+=1
        return self.visits[key]
    def slot(self,lease,name,act,ref,origin):
        self.active[lease,name]=ref
        self.peak_active=max(self.peak_active,len(self.active))
        if self.peak_active>CAP_SLOTS: raise Scope({'kind':'slot-cap'})
        return Bound(ref,act,name,origin)
    def dispose(self,lease,name=None):
        if name is not None:
            if (lease,name) in self.active:
                del self.active[lease,name]
                self.released+=1
            return
        for l,s in list(self.active):
            if l==lease:self.dispose(l,s)
    def bill(self,op,d,n,act,seen,cost,build,evidence=None,widths=None):
        if self.records['private-event']>=CAP_EVENTS:
            raise Scope({'kind':'event-cap','site':[d,n],'visit':seen})
        w,c=cost; before=[self.w,self.c]
        kw=dict(op=op,site=[d,n],visit=seen,activation=act,before=before,prefix=self.paid)
        if evidence is not None: kw['evidence']=evidence
        if self.w < w:
            if widths is None:
                final=dict(primary='work',phase='PairCheck' if c else 'WorkCheck',
                           requested=[w,c],deficits=[w-self.w,max(0,c-self.c)],fragments=['Quote','PairCheck' if c else 'WorkCheck'])
            else:
                lo,hi=size_interval(op,*widths)
                final=dict(primary='work',phase='WorkCheck', requested=[w,lo if lo==hi else None],
                       deficits=[w-self.w,None],c_image=[max(0,lo-self.c),max(0,hi-self.c)],
                       fragments=['Quote','WorkCheck','WidthEvidence'])
                self.phases['width-evidence']+=1
        else:
            if widths is not None:
                ref_spec=build()
                c=bits(ref_spec[1])
                self.phases['size-pass']+=1
            if self.c < c:
                frag=(['Quote','WorkCheck','WorkHold','SizePass','ConstructionCheck','Release']
                      if widths is not None else ['Quote','PairCheck'])
                final=dict(primary='construction',phase='ConstructionCheck' if widths is not None else 'PairCheck',
                       requested=[w,c],deficits=[0,c-self.c],fragments=frag)
            else:
                self.w-=w; self.c-=c;self.paid+=1
                key=ref_spec if widths is not None else build()
                v=None
                if key is not None:
                    if type(key) is tuple:
                        self.formed_misses+=int(key not in self.intern)
                        v=self.value(*key)
                    else:v=key
                frag=(['Quote','WorkCheck','WorkHold','SizePass','ConstructionCheck','FullHold','Stage','Commit']
                      if widths is not None else ['Quote','PairCheck' if c else 'WorkCheck','FullHold','Stage','Commit'])
                self.record('private-event',**kw,phase='Commit',requested=[w,c],debit=[w,c],
                            available=[self.w,self.c],value=v,ordinal=self.paid,fragments=frag)
                self.kinds[op]+=1
                totals=self.by_kind.setdefault(op,[0,0,0]);totals[0]+=1;totals[1]+=w;totals[2]+=c
                if (d,n,seen)==self.selection:
                    self.selected={'debit':[w,c],'available':[self.w,self.c], 'ordinal':self.paid,'activation':act}
                return (v,self.paid)
        st=dict(**kw,**final,available=before,debit=[0,0])
        self.record('private-event',**st)
        raise Stop(st)
    def fresh(self):
        self.lease_next+=1;self.logical_next+=1
        return self.lease_next,self.logical_next
    def enter(self,d,n,act,physical):
        if physical>64 and self.first_over64 is None:
            self.first_over64={'depth':physical,'target':d,'root':n,'activation':act,'paid_prefix':self.paid}
        if physical>self.frames:
            self.frames=physical;self.max_site=[d,n,act]
        if physical>self.cap:raise Scope({'kind':'frame-cap','target':d,'depth':physical,'paid_prefix':self.paid})
    def invoke(self,d,values,sup,lease,act,physical):
        self.enter(d,self.defs[d]['root'],act,physical)
        while True:
            forget=False
            env={}
            for p,v,e in zip(self.defs[d]['parameters'],values,sup,strict=True):
                key=d+'.'+p; env[key]=self.slot(lease,key,act,v,e)
            try:
                ret=self.eval(d,self.defs[d]['root'],env,lease,act,physical,())
                if isinstance(ret,Tail):
                    forget=ret.action=='leak'
                else:return ret
            finally:
                if not forget:self.dispose(lease)
            values,sup,lease,act=ret.values,ret.suppliers,ret.lease,ret.logical
    def reuse(self,d,target,edges):
        mode=self.fault
        real=all(x in INHERITS for x in edges)
        if mode=='REUSE_OTHER': return real
        if d!=target:return False
        if mode=='lets-only':return all(x=='let-body' for x in edges)
        if mode=='NO_BRANCH':return real and 'selected' not in edges
        if mode=='NO_ELSE':return real and 'else' not in edges
        if mode=='NO_LET':return real and 'let-body' not in edges
        if mode=='NO_NESTED':return real and sum(x in ('selected','else') for x in edges)<2
        if mode=='NO_ROOT':return bool(edges) and real
        if mode=='ANY_CHOSEN_LAST':return real or bool(edges and edges[-1] in ('selected','else'))
        if mode in FALSE_POSITIVE:return all(x in INHERITS or x==FALSE_POSITIVE[mode] for x in edges)
        return real
    def eval(self,d,n,env,lease,act,depth,edges):
        form=self.defs[d]['sites'][n]
        op,*a=form
        seen=self.visit(d,n,act)
        ev=lambda site,edge: self.eval(d,site,env,lease,act,depth,edges+(edge,))
        def pay(kind,cost,build,evidence=None,widths=None):
            return self.bill(kind,d,n,act,seen,cost,build,evidence,widths)
        f=self.fault
        if op=='local':
            b=env[a[0]];alive=(lease,b.name) in self.active
            self.early_reads+=int(not alive)
            return pay('local',(1,0),lambda:b.ref,{'binder':b.name,'ref':b.ref,'binding_activation':b.owner,
                                                   'held_at_read':alive,'origin':b.origin_event})
        if op=='literal':
            r=self.root_catalogue[a[0]]
            return pay('literal',(1,0),lambda:r,{'pool':a[0]})
        if op=='let':
            ref,e=ev(a[0],'let-init');name=d+'.'+n
            self.note_structure('let-extension',d,n,act,seen,binder=name,ref=ref,origin=e)
            b=self.slot(lease,name,act,ref,e)
            try:
                if f=='DISCARD_PENDING_LET' and self.defs[d]['sites'][a[0]][0]=='case_of':return (ref,e)
                return self.eval(d,a[1],env|{name:b},lease,act,depth,edges+('let-body',))
            finally:self.dispose(lease,name)
        if op=='case_of':
            self.note_structure('analysis-enter',d,n,act,seen)
            try:ref,e=ev(a[0],'subject')
            except Stop as stop:
                s=stop.item
                self.note_structure('analysis-subject-cut',d,n,act,seen,cut=[s['site'],s['visit'],s['primary']])
                raise
            kind,z=self.store[ref]
            if kind!='c' or z[0]!=a[1]:
                self.note_structure('analysis-select',d,n,act,seen,selected='outside',ref=ref,origin=e)
                return (self.none,None)
            for j,(k,child) in enumerate(a[2]):
                if z[1]==k:
                    name=d+'.'+n+'.b'+str(j); bv=z[2]
                    past=self.history.get((d,n))
                    self.history[d,n]=(j,bv)
                    if f=='STALE_ALTERNATING_BRANCH' and past is not None and past[0]!=j and a[1]=='flip':
                        bv=past[1]
                    self.note_structure('analysis-select',d,n,act,seen,selected=j,ordinal=k,ref=ref,origin=e,binder=name,payload=bv)
                    b=self.slot(lease,name,act,bv,e)
                    try:return self.eval(d,child,env|{name:b},lease,act,depth,edges+('selected',))
                    finally:self.dispose(lease,name)
            self.note_structure('analysis-select',d,n,act,seen,selected='else',ordinal=z[1],ref=ref,origin=e)
            return ev(a[3],'else')
        if op=='call':
            target=a[0]
            actual_tail=all(x in INHERITS for x in edges)
            reuse=self.reuse(d,target,edges)
            call_env=env.copy()
            vs=[];es=[]
            if f=='RELEASE_OLD_BEFORE_ARGUMENTS' and reuse and d==target:
                self.dispose(lease)
            for j,child in enumerate(a[1]):
                if reuse and d==target and j==len(a[1])-1 and vs:
                    if f=='OVERWRITE_INNER_BRANCH':
                        candidates=[k for k in call_env if k.rsplit('.',1)[-1].startswith('b') and k.count('.')==2]
                        if candidates:
                            k=candidates[-1];orig=call_env[k];call_env[k]=Bound(vs[0],orig.owner,k,orig.origin_event)
                    if f=='OVERWRITE_OUTER_BINDER':
                        candidates=[k for k in call_env if k not in {d+'.'+p for p in self.defs[d]['parameters']}]
                        if candidates:
                            k=candidates[0];orig=call_env[k];call_env[k]=Bound(vs[0],orig.owner,k,orig.origin_event)
                v,e=self.eval(d,child,call_env,lease,act,depth,edges+('argument',))
                vs.append(v);es.append(e)
                if f=='WRITE_ARGUMENTS_IN_PLACE' and reuse and d==target:
                    k=d+'.'+self.defs[d]['parameters'][j];old=call_env[k]
                    call_env[k]=Bound(v,old.owner,k,e)
            if any(e is None or e in self.assigned or e>self.paid for e in es) or len(es)!=len(set(es)):
                raise Scope({'kind':'unsupported-call-witness','site':[d,n],'visit':seen})
            self.assigned.update(es);self.assign_count+=len(es)
            wires=es.copy()
            if f=='DUPLICATE_ARGUMENT_WITNESS' and reuse and d==target:
                for i in range(len(vs)):
                    if vs[i] in vs[:i]:
                        wires[i]=wires[vs.index(vs[i])]
                        self.bad_assignments+=1
            if f=='DROP_ALIASED_ARGUMENT' and reuse and d==target:
                for i,v in enumerate(vs.copy()):
                    if v in vs[:i]:
                        vs[i]=env[d+'.'+self.defs[d]['parameters'][i]].ref
            if f=='REUSE_OTHER_AS_SELF' and actual_tail and d in ('f','g') and target in ('f','g') and target!=d:
                target=d
            _,comm=pay('call',(1,0),lambda:None,{'target':target,'args':vs,'witnesses':wires})
            nl,na=self.fresh()
            if f=='REUSE_LOGICAL_ACTIVATION' and reuse and d==target:na=act
            if reuse:self.frame_reuses['self' if target==d else 'other']+=1
            self.transfer_hash.update(ordered_json([d,n,seen,act,target,na,reuse,vs,wires]))
            if reuse and actual_tail and target==d:
                return Tail(tuple(vs),tuple(es),na,nl,comm,'leak' if f=='LEAK_OLD_SLOTS' else 'clean')
            out=self.invoke(target,tuple(vs),tuple(es),nl,na,depth if reuse else depth+1)
            return (out[0],comm) # The call itself, not a callee body event, supplies its result.
        if op=='tuple':
            refs=tuple(ev(ch,'field')[0] for ch in a[0])
            return pay('tuple',(sum(self.contrib(v) for v in refs)+len(refs)+1,len(refs)+1),lambda:('t',refs),{'slots':refs})
        if op=='case':
            ref,e=ev(a[2],'payload')
            return pay('case',(self.contrib(ref)+2,2),lambda:('c',(a[0],a[1],ref)),{'choice':a[0],'ordinal':a[1],'held':ref,'origin':e})
        if op=='get':
            u,e=ev(a[0],'get');v,h=ev(a[1],'get')
            ku,s=self.store[u]; kv,t=self.store[v]
            res=lambda: s[t] if ku=='t' and kv=='n' and t<len(s) else self.none
            return pay('get',(self.contrib(u)+self.contrib(v)+1,0),res,{'operands':[u,v],'origins':[e,h]})
        if op=='length':
            ref,e=ev(a[0],'length')
            k,x=self.store[ref]
            if k!='t':
                return pay('length',(self.contrib(ref)+1,0),lambda:self.none,{'operand':ref,'origin':e})
            j=len(x)
            return pay('length',(1+bits(j),bits(j)),lambda:('n',j),{'operand':ref,'origin':e,'arity':j})
        if op=='prim':
            k=a[0];u,e=ev(a[1][0],'primitive');v,h=ev(a[1][1],'primitive')
            ku,s=self.store[u];kv,t=self.store[v]
            evid={'operands':[u,v],'origins':[e,h]}
            if ku!='n' or kv!='n':return pay(k,(self.contrib(u)+self.contrib(v)+1,0),lambda:self.none,evid)
            x,y=bits(s),bits(t);w=quote_num(k,x,y);evid['widths']=[x,y]
            if k=='compare':
                return pay(k,(w,2),lambda:('c',('order',int(s>=t)+int(s>t),self.value('t',()))),evid)
            return pay(k,(w,0),lambda:('n',s+t if k=='add' else max(0,s-t)),evid,(x,y))
        raise ValueError('no row')
    def run(self):
        l,a=self.fresh()
        try:
            _,entry=self.bill('entry',self.entry,'[entry]',a,1,(1,0),lambda:self.arg,
                              {'admitted':self.arg})
            ref,e=self.invoke(self.entry,(self.arg,),(entry,),l,a,1)
            raw={'kind':'return','value':self.render(ref)}
        except Stop as stop:
            s=stop.item
            raw={'kind':'allowance-stop','primary':s['primary']}
            reason={k:s[k] for k in ('site','visit','activation','phase','primary','before','requested','deficits','prefix')}
            if 'c_image' in s:reason['c_image']=s['c_image']
        except Scope as stop:
            raw={'kind':'CAPPED','reason':stop.item}
        if raw['kind']!='CAPPED':
            sample={k:self.selected[k] for k in ('debit','available')} if self.selected else {'debit':[0,0],'available':[self.w,self.c]}
            self.record('public-projection',ordinary=raw,linked=sample)
        else:
            sample=None
        out=dict(result=raw,stop=reason if raw['kind']=='allowance-stop' else None,
                 paid=self.paid,work=self.target_grant[0]-self.w,construction=self.target_grant[1]-self.c,
                 remaining=[self.w,self.c],max_frames=self.frames,max_frame_at=self.max_site,
                 first_over64=self.first_over64,reuse=dict(self.frame_reuses),
                 dispatch_reaches=self.site_reaches,logical_activations=self.logical_next,
                 paid_by_kind=self.by_kind,records=dict(self.records),printed_lines=sum(self.records.values()),
                 modeled_bytes=self.byte_count,record_sha256=self.h.hexdigest(),
                 transfer_sha256=self.transfer_hash.hexdigest(),linked=sample,selected_event=self.selected,formed_misses=self.formed_misses,
                 witness_assignments=self.assign_count,bad_assignment_count=self.bad_assignments,
                 held_slots_peak=self.peak_active,held_slots_end=len(self.active),released_slots=self.released,
                 reads_after_early_slot_release=self.early_reads,phase_counts=dict(self.phases))
        if self.keep_rows:out['rows']=self.rows
        return out

def measure(doc,fault='baseline',max_frames=CAP_FRAMES,record=False):
    return Run(doc,fault,max_frames,record).run()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('document');p.add_argument('--fault',default='baseline')
    p.add_argument('--frames',type=int,default=CAP_FRAMES);p.add_argument('--trace',action='store_true')
    args=p.parse_args()
    print(json.dumps(measure(read_doc(args.document),args.fault,args.frames,args.trace),ensure_ascii=False,indent=2))
