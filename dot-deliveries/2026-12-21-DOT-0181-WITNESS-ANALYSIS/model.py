"""Finite desk evaluator for B6 choice analysis and B8 comparison. No compiler imports.

Source rows: PROGRAM-INPUT 19–41,49,53–70,74–84,127–133,165–171;
CHOICE 11–38,44–46,78–84; ANALYSIS 9–27,64–80,104–107;
CASE 23–27,77–86; COMPARE 7–23; LINKED-EXACT 3–7.
The trace below is a typed observation model, not a native stream decoder.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

BUILTINS = {'option':2,'order':3,'truth':2}
EMPTY = ('tuple', ())
NONE = ('case','option',2,0,EMPTY)
MAX_REACH = 512
MAX_DEPTH = 64  # desk bound, not a native frame measurement

def wn(n):
    return max(1, n.bit_length())

def contrib(v):
    return wn(v[1]) if v[0] == 'natural' else 1

def show(v):
    k = v[0]
    if k == 'natural':
        return v[1]
    if k == 'tuple':
        return ['tuple',*(show(x) for x in v[1])]
    return [v[1],v[3],show(v[4])]

def flat(v):
    if v[0] == 'natural':
        return str(v[1])
    if v[0] == 'tuple':
        return '⟨'+','.join(flat(x) for x in v[1])+'⟩'
    return f'{v[1]}.{v[3]}({flat(v[4])})'

def write(p, v):
    Path(p).write_text(json.dumps(v, ensure_ascii=False, indent=2, sort_keys=True)+'\n', encoding='utf-8')

class Cut(Exception):
    def __init__(self, kind, reason, key, **extra):
        self.out = {'kind':kind,'reason':reason,'key':list(key), **extra}

class Desk:
    def __init__(self, d, observer, fault=''):
        self.d=d
        self.profile=d['context']['descriptors']['profile']
        self.entry_site='entry' if d['batch']=='B6' else '[entry]'
        self.defs=d['program']['definitions']
        self.entry=d['program']['entry']
        self.observer=observer
        self.fault=fault
        self.select=tuple(d['selection'])
        self.schedule=d['context']['schedule']
        self.balance=[d['grant'].get('W'),d['grant'].get('C')]
        self.names={}
        self.pool={}
        self.intern={}
        self.analysis_map={}
        self.selected=None
        self.events=[]
        self.structure=[]
        self.order=[]
        self.visits=Counter()
        self.count=0
        self.activation=1
        self.max_frames=1
        self.abound={}
        self.used=set()
        self.notes=set()

    def children(self, n):
        k=n[0]
        if k in ('tuple','prim','call'):
            return n[-1]
        if k == 'let':
            return n[1:3]
        if k == 'case':
            return n[3:4]
        if k == 'case_of':
            return [n[1]]+[r[1] for r in n[3]]+([n[4]] if n[4] is not None else [])
        return []

    def grounds(self):
        D=self.d
        out=[]
        def issue(code, **cells):
            if self.fault != 'drop-'+code:
                out.append({'code':code, **cells})
        os=D.get('offered',[])
        if len(os)!=1:
            return [{'code':'unmodeled-offer-vector'}],None
        offers=D.get('admissions',{})
        label=offers.get(os[0])
        for a in ('W','C'):
            if a not in D['grant']:
                issue('missing-grant',axis=a)
        if self.profile not in ('b4-pair','b8-pair','a3a-pair'):
            issue('missing-profile')
        if label is None:
            issue('unadmitted-handle',handle=os[0])
            if self.fault=='drop-unadmitted-handle':
                label=next(iter(D['pool']))
        if self.fault=='drop-missing-grant':
            self.balance=[lim if lim is not None else 0 for lim in self.balance]
        self.names=dict(BUILTINS)
        decl=D['declarations']
        if isinstance(decl,dict):
            decl=list(decl.items())
        owners=Counter(x[0] for x in decl)
        for nm,n in decl:
            if nm in BUILTINS:
                issue('builtin-redeclared',name=nm)
            elif owners[nm]>1:
                if nm not in self.names:
                    issue('duplicate-declaration',name=nm)
            self.names[nm]=n if nm not in BUILTINS and owners[nm]==1 else None
        live={}
        def walk(fn,sid,env,active):
            if sid in active:
                issue('invalid-scope',site=[fn,sid],detail='cycle')
                return
            specs=self.defs[fn]['sites']
            if sid not in specs:
                issue('invalid-scope',site=[fn,sid],detail='absent-site')
                return
            if sid in live[fn]:
                # The supplied B8 roots permit sharing. Scoped forms are the bounded fixture domain.
                return
            live[fn].add(sid)
            n=specs[sid]; k=n[0]
            if k=='local' and n[1] not in env:
                issue('invalid-scope',site=[fn,sid],detail='unbound-local')
            elif k=='let':
                walk(fn,n[1],env,active|{sid})
                walk(fn,n[2],env|{f'{fn}.{sid}'},active|{sid})
                return
            elif k=='case_of':
                walk(fn,n[1],env,active|{sid})
                for i, (_,body) in enumerate(n[3]):
                    walk(fn,body,env|{f'{fn}.{sid}.b{i}'},active|{sid})
                if n[4] is not None:
                    walk(fn,n[4],env,active|{sid})
                return
            for child in self.children(n):
                walk(fn,child,env,active|{sid})
        for fn, form in self.defs.items():
            live[fn]=set()
            if 'root' not in form:
                issue('unmodeled-ruled-definition',definition=fn)
                continue
            walk(fn,form['root'],{f'{fn}.{p}' for p in form['parameters']},set())
        roots=[label] if label is not None else []
        pending_restriction=[]
        for fn, form in self.defs.items():
            for sid,n in form['sites'].items():
                if sid not in live[fn] and self.profile=='b8-pair':
                    continue
                k=n[0]
                if k=='literal':
                    roots.append(n[1])
                if k=='case_of' and self.profile=='a3a-pair':
                    issue('missing-operation-row',site=[fn,sid],op='case_of')
                if k=='call':
                    if self.profile=='b8-pair':
                        issue('missing-operation-row',site=[fn,sid],op='call')
                    elif n[1] not in self.defs or len(n[2])!=len(self.defs[n[1]]['parameters']):
                        issue('invalid-scope',site=[fn,sid],detail='call-arity')
                if k not in ('case','case_of'):
                    cn=None
                else:
                    cn=n[1] if k=='case' else n[2]
                    if cn not in self.names and not (k=='case' and self.fault=='drop-constructor-unknown-choice'):
                        issue('unknown-choice',site=[fn,sid],name=cn)
                size=self.names.get(cn)
                if k=='case' and size is not None and n[2]>=size:
                    issue('constructor-range',site=[fn,sid],choice=cn,count=size,ordinal=n[2])
                if k=='case_of':
                    ranks=[r[0] for r in n[3]]
                    if size is not None:
                        for ordinal in ranks:
                            if ordinal>=size:
                                issue('arm-range',site=[fn,sid],choice=cn,count=size,ordinal=ordinal)
                    for rank,ct in sorted(Counter(ranks).items()):
                        if ct>1:
                            issue('duplicate-arm',site=[fn,sid],ordinal=rank)
                    if n[4] is None and size is not None and any(i not in ranks for i in range(size)):
                        issue('incomplete-coverage',site=[fn,sid],choice=cn,count=size,covered=sorted(set(ranks)))
                    self.analysis_map[(fn,sid)]=(cn,size,{o:(i,t) for i,(o,t) in enumerate(n[3])},n[4])
                exprs=[]
                if k=='case':
                    exprs=[n[3]]
                elif k in ('tuple','call','prim'):
                    exprs=n[-1]
                for e in exprs:
                    cur=e; seen=set()
                    while cur in form['sites'] and cur not in seen:
                        seen.add(cur); sub=form['sites'][cur]
                        if sub[0]=='let':
                            cur=sub[2]; continue
                        if sub[0]=='case_of' and self.fault!='drop-structural-operand-screen':
                            pending_restriction.append({'code':'structural-operand-screen','site':[fn,sid],'operand':e,'analysis':cur})
                        break
        def validate(ref,place,seen):
            raw=D['pool'].get(ref)
            if raw is None or ref in seen:
                issue('invalid-pool',reference=ref,root=place)
                return
            if isinstance(raw,int):
                v=('natural',raw)
            elif raw[0]=='natural':
                w,digits=raw[1:]
                if w<1 or len(digits)!=w or set(digits)-{'0','1'} or (w>1 and digits[-1]!='1'):
                    issue('bad-natural-width',reference=ref,root=place)
                v=('natural',int(digits[::-1],2))
            elif raw[0]=='tuple':
                xs=[validate(child,place,seen|{ref}) for child in raw[1]]
                if any(x is None for x in xs):
                    return
                v=('tuple',tuple(xs))
            elif raw[0]=='case':
                nm,n,j,payload=raw[1:]
                if j>=n:
                    issue('root-case-range',reference=ref,root=place,choice=nm,count=n,ordinal=j)
                expected=self.names.get(nm)
                if nm not in self.names or expected is not None and n!=expected:
                    issue('root-choice-descriptor',reference=ref,root=place,choice=nm,count=n,program_count=expected)
                pl=validate(payload,place,seen|{ref})
                if pl is None:
                    return
                v=('case',nm,n,j,pl)
            else:
                issue('invalid-pool',reference=ref,root=place)
                return
            self.pool[ref]=v
            self.intern.setdefault(v,ref)
            return v
        for i, ref in enumerate(roots + D.get('builtin_pool',[])):
            validate(ref,i,set())
        if self.observer=='linked-exact' or self.fault=='validate-ordinary-selection':
            fn,sid,v=self.select
            if v<1:
                issue('invalid-selection-visit')
            n=self.defs.get(fn,{}).get('sites',{}).get(sid)
            if (fn!=self.entry or sid!=self.entry_site) and n is None:
                issue('unknown-selection')
            if n is not None and n[0] in ('let','case_of'):
                issue('structural-selection')
        self.intern.setdefault(EMPTY,'[builtin-empty-tuple]')
        self.intern.setdefault(NONE,'[builtin-none]')
        if not out and pending_restriction:
            out=pending_restriction[:1]
        return out,label

    def evkey(self, fn,sid):
        self.count+=1
        if self.count>MAX_REACH:
            raise Cut('capped','desk-reach-limit',(fn,sid,0))
        self.visits[fn,sid]+=1
        return fn,sid,self.visits[fn,sid]

    def struct(self,k,key,activation,**detail):
        self.structure.append(dict(kind=k,key=list(key),activation=activation,**detail))
        self.order.append(['s',len(self.structure)-1])

    def charge(self,k,key,act,q,src=None,stage=None):
        q=list(q)
        now=self.balance[:]
        if self.fault in ('extra-work-'+k,'extra-construction-'+k):
            q[0 if self.fault.startswith('extra-work-') else 1]+=1
        if self.fault=='reduce-work-'+k:
            q[0]=max(0,q[0]-1)
        if self.fault=='reduce-construction-'+k:
            q[1]=max(0,q[1]-1)
        if self.schedule!='no-external-interruption' and tuple(self.schedule['selection'])==key and self.schedule['after']=='before-quote' and self.fault!='skip-before-quote-stop':
            self.struct('host-before-quote',key,act,cause=self.schedule['cause'])
            raise Cut('host-stop','before-quote',key,cause=self.schedule['cause'])
        e=dict(kind=k,key=list(key),activation=act,quote=q,before=now,source=src)
        e['check']='PairCheck' if k in ('tuple','case','compare','add','wrong-compare') else 'WorkCheck'
        self.events.append(e)
        self.order.append(['e',len(self.events)-1])
        w,c=q
        wf=max(0,w-now[0]);cf=max(0,c-now[1])
        if self.fault=='strict-work' and now[0]==w and w:
            wf=1
        if self.fault=='strict-construction' and now[1]==c and c:
            cf=1
        if self.fault=='drop-work-check':
            wf=0
        if self.fault=='drop-construction-check':
            cf=0
        if wf or cf:
            reason='construction' if cf and (not wf or self.fault=='construction-first') else 'work'
            e.update(terminal='refusal',axis=reason,deficits=[wf,cf],debit=[0,0],after=now)
            if self.fault=='erase-first-refusal-origin':
                e['key']=['unknown','unknown',0]
            if self.fault=='scan-on-refusal' and k=='compare':
                e['unexpected_payload_read']=True
            if self.fault=='hold-on-refusal':
                e['hold']=q
            if self.fault=='omit-secondary-deficit' and wf and cf:
                e['deficits']=[wf,None]
            raise Cut('allowance-stop',reason,key if self.fault!='erase-first-refusal-origin' else ('unknown','unknown',0))
        e['hold']=q
        if self.schedule!='no-external-interruption' and tuple(self.schedule['selection'])==key and self.schedule['after']=='hold' and self.fault!='skip-hold-stop':
            phase='hold'
            if self.fault=='no-release-on-hold-stop':
                self.balance=[now[0]-w,now[1]-c]
                e.update(terminal='interrupted',phase=phase,release=None,debit=[0,0],after=self.balance[:])
            else:
                e.update(terminal='interrupted',phase=phase,release=q,debit=[0,0],after=now)
            raise Cut('host-stop',phase,key,cause=self.schedule['cause'])
        self.balance=[now[0]-w,now[1]-c]
        e.update(terminal='commit',debit=q,after=self.balance[:])
        if stage:
            e['stage']=stage()
        if (self.select==key and self.fault not in ('omit-selected-commit','ignore-selected-visit')) or (
             self.fault=='ignore-selected-visit' and self.select[:2]==key[:2] and self.selected is None):
            self.selected=dict(debit=q,available=self.balance[:],kind='selected-commit')
        if self.schedule!='no-external-interruption' and tuple(self.schedule['selection'])==key and self.schedule['after']=='commit' and self.fault!='skip-commit-stop':
            raise Cut('host-stop','commit',key,cause=self.schedule['cause'])
        return key

    def ref(self,v):
        if v not in self.intern:
            self.intern[v]=f'formed.{sum(s.startswith("formed.") for s in self.intern.values())+1}'
        return self.intern[v]

    def eval(self, fn,sid,env,activation,frames,tail):
        if frames>MAX_DEPTH:
            raise Cut('capped','desk-frame-limit',(fn,sid,0))
        self.max_frames=max(frames,self.max_frames)
        while True:
            key=self.evkey(fn,sid)
            n=self.defs[fn]['sites'][sid]
            k=n[0]
            if k=='let':
                init=self.eval(fn,n[1],env,activation,frames,False)
                binder=f'{fn}.{sid}'
                env=dict(env); env[binder]=init
                self.struct('let-extension',key,activation,binder=binder,reference=self.ref(init[0]),origin=init[1])
                sid=n[2]
                continue
            if k=='case_of':
                if self.fault!='omit-analysis-enter':
                    self.struct('analysis-enter',key,activation,subject=n[1])
                try:
                    sv,source=self.eval(fn,n[1],env,activation,frames,False)
                except Cut as exc:
                    if self.fault!='omit-subject-cut':
                        self.struct('analysis-subject-cut',key,activation,root_cut=exc.out)
                    if self.fault=='fabricate-selection-after-subject-cut':
                        self.struct('analysis-select',key,activation,arm='none',fabricated=True)
                    raise
                ch,count,branches,els=self.analysis_map[fn,sid]
                if self.fault=='name-only-choice-match':
                    match=sv[0]=='case' and sv[1]==ch
                elif self.fault=='ordinal-only-choice-match':
                    match=sv[0]=='case'
                else:
                    match=sv[0]=='case' and sv[1:3]==(ch,count)
                if self.fault=='paid-analysis':
                    self.charge('analysis-fee',key,activation,(1,0))
                sel=dict(reference=self.ref(sv),origin=source,choice=[ch,count],subject=show(sv))
                if not match and self.fault=='outside-as-else' and els is not None:
                    match=True
                    arm=None
                else:
                    arm=branches.get(sv[3]) if match else None
                if match and self.fault=='take-last-arm' and branches:
                    arm=next(reversed(branches.values()))
                if match and self.fault=='take-first-arm' and branches:
                    arm=next(iter(branches.values()))
                if match and arm is not None and els is not None and self.fault=='eager-else-on-match':
                    self.eval(fn,els,env,activation,frames,False)
                if match and self.fault=='branch-default-instead-of-else' and arm is None and branches:
                    arm=next(iter(branches.values()))
                if match and self.fault=='branch-index-as-ordinal' and n[3]:
                    arm=(sv[3],n[3][sv[3]][1]) if sv[3]<len(n[3]) else None
                if not match or (arm is None and (els is None or self.fault=='missing-else')):
                    if self.fault=='paid-none':
                        self.charge('none-fee',key,activation,(1,0))
                    if self.fault=='read-payload-outside-choice':
                        sel['payload_slot_read']=True
                    self.struct('analysis-select',key,activation,arm='none',**sel)
                    v=NONE if self.fault!='outside-returns-subject' else sv
                    return v,list(key)
                if arm is None:
                    if self.fault=='read-payload-in-else':
                        sel['payload_slot_read']=True
                    self.struct('analysis-select',key,activation,arm='else',**sel)
                    sid=els
                    continue
                pos,body=arm
                binder=f'{fn}.{sid}.b{pos}'
                narrow=f'{fn}.{sid}.b{sv[3]}' if self.fault=='binder-ordinal-as-position' else binder
                p=sv[4]
                if self.fault=='binder-subject':
                    p=sv
                if self.fault=='binder-none':
                    p=NONE
                if self.fault=='binder-flatten-case' and p[0]=='case':
                    p=p[4]
                if self.fault=='binder-flatten-tuple' and p[0]=='tuple':
                    p=p[1][0] if p[1] else NONE
                if self.fault=='flatten-nonempty-payload-tuple' and p[0]=='tuple' and p[1]:
                    p=p[1][0]
                if self.fault=='replace-payload-positional' and pos>0:
                    p=NONE
                skip_read=self.fault=='skip-payload-slot-read'
                if self.fault=='skip-unused-payload-slot-read':
                    # Static use in that arm, independent of runtime branch choice.
                    todo=[body]; seen=set(); used_here=False
                    nodes=self.defs[fn]['sites']
                    while todo:
                        a=todo.pop()
                        if a in seen: continue
                        seen.add(a)
                        part=nodes[a]
                        if part==['local',binder]: used_here=True
                        todo.extend(self.children(part))
                    skip_read=not used_here
                if self.fault!='omit-analysis-select':
                    self.struct('analysis-select',key,activation,arm='branch',position=pos,binder=narrow,
                                payload=self.ref(p),payload_slot_read=not skip_read,**sel)
                env=dict(env); env[narrow]=(p,list(key))
                if self.fault=='analysis-creates-activation':
                    self.activation+=1;activation=self.activation
                sid=body
                continue
            if k in ('local','literal'):
                if k=='literal':
                    v=self.pool[n[1]]
                    src={'pooled_reference':n[1]}
                else:
                    bind=n[1]
                    if bind not in env:
                        raise Cut('model-fault','missing-binding',key,binder=bind)
                    if self.fault=='nonlocal-joined-value' and self.defs[fn]['sites'].get(bind.split('.')[-1], [''])[0]=='let':
                        bind=f'{fn}.{self.defs[fn]["parameters"][0]}'
                    if self.fault=='nearest-analysis-binder' and '.b' in bind:
                        bind=next((b for b in reversed(env) if '.b' in b),bind)
                    v,from_=env[bind]
                    src={'binder':bind,'bound_origin':from_}
                self.charge(k,key,activation,(1,0),src,lambda: {'reference':self.ref(v),'value':show(v)})
                return v,list(key)
            if k in ('tuple','case','prim','call'):
                xs=n[3:4] if k=='case' else n[-1]
                work=list(xs)
                if (self.fault=='reverse-fields' and k=='tuple' or
                    self.fault=='reverse-compare-operand-evaluation' and k=='prim' and n[1]=='compare' or
                    self.fault=='reverse-call-arguments' and k=='call'):
                    work.reverse()
                vals=[]
                for child in work:
                    if self.fault=='collapse-shared-comparison-site' and k=='prim' and n[1]=='compare' and len(vals)==1 and work[0]==work[1]:
                        vals.append(vals[0]); continue
                    try:
                        vals.append(self.eval(fn,child,env,activation,frames,False))
                    except Cut:
                        if self.fault=='erase-pending-operand-prefix':
                            vals=[]
                        if vals:
                            self.struct('pending-operands',key,activation,obtained=[o for _,o in vals])
                        raise
                if work!=list(xs) and self.fault!='reverse-fields':
                    vals.reverse()
                if self.fault=='reverse-compare-argument-positions' and k=='prim' and n[1]=='compare':
                    vals.reverse()
                vv=[v for v,_ in vals]
                origins=[s for _,s in vals]
                src={'operand_origins':origins,'operand_refs':[self.ref(v) for v in vv]}
                if k=='tuple':
                    j=len(vv)
                    if self.fault=='reverse-staged-slots':
                        vv.reverse()
                    v=('tuple',tuple(vv))
                    self.charge(k,key,activation,(sum(map(contrib,vv))+j+1,j+1),src,lambda:{'reference':self.ref(v),'value':show(v)})
                    return v,list(key)
                if k=='case':
                    nm,j=n[1:3];v=('case',nm,self.names.get(nm,-1),j,vv[0])
                    if self.fault=='construct-tag-zero':
                        v=('case',nm,self.names.get(nm,-1),0,vv[0])
                    if self.fault=='case-choice-discarded':
                        v=('case','option',2,j%2,vv[0])
                    if self.fault=='construct-payload-none':
                        v=('case',nm,self.names.get(nm,-1),j,NONE)
                    a=contrib(vv[0]) if self.fault!='case-natural-width-one' else 1
                    billw=a+2
                    billc=2
                    if self.fault=='discount-case-content-hit' and v in self.intern:
                        billc=0
                    self.charge(k,key,activation,(billw,billc),src,lambda:{'reference':self.ref(v),'value':show(v)})
                    return v,list(key)
                if k=='call':
                    callee=n[1]
                    if any(not isinstance(o,list) or tuple(o) in self.used or not any(x['key']==o and x['terminal']=='commit' for x in self.events) for o in origins) or len({tuple(x) for x in origins})!=len(origins):
                        raise Cut('outside-trial','unverified-earlier-commit',key)
                    self.used.update(tuple(x) for x in origins)
                    self.activation+=1
                    a2=self.activation
                    if self.fault=='erase-call-witness':
                        src['operand_origins']=[]
                    self.charge('call',key,activation,(1,0),src,lambda:{'target':callee,'callee_activation':a2})
                    form=self.defs[callee]
                    e2={f'{callee}.{p}':a for p,a in zip(form['parameters'],vals)}
                    if tail and fn==callee and self.fault=='tail-keeps-caller-bindings':
                        e2={f'{callee}.{p}':env[f'{callee}.{p}'] for p in form['parameters']}
                    # Modeled frame usage only; source meters every invocation.
                    f2=frames if tail and fn==callee and self.fault!='no-tail-frame-reuse' else frames+1
                    if self.fault=='reset-visits-on-call':
                        self.visits.clear()
                    ret,origin=self.eval(callee,form['root'],e2,a2,f2,True)
                    return ret,(list(key) if self.fault!='nested-call-witness-from-body' else origin)
                op=n[1]
                if op=='divmod':
                    raise Cut('not-run','divmod-rule-not-bound-for-comparison-audit',key)
                if op not in ('compare','add'):
                    raise Cut('not-run','primitive-not-modeled',key,operation=op)
                x,y=vv
                if x[0]!='natural' or y[0]!='natural':
                    # Explicitly conditional for B8: CASE 81–84 invokes the contextual
                    # wrong-kind row, but the current allowlist omits that row's B8 page.
                    if self.profile=='b8-pair':
                        self.notes.add('wrong-kind consequent conditional on contextual B8 row (h(x)+h(y)+1,0)->none')
                    v=NONE
                    side=(x[0]!='natural',y[0]!='natural')
                    broken={'coerce-left-nonnatural':(True,False),'coerce-right-nonnatural':(False,True),
                            'coerce-both-nonnatural':(True,True)}
                    if self.fault=='wrong-kind-coerce-zero' or broken.get(self.fault)==side:
                        x=x if x[0]=='natural' else ('natural',0)
                        y=y if y[0]=='natural' else ('natural',0)
                    else:
                        self.charge('wrong-compare',key,activation,(contrib(x)+contrib(y)+1,0),src,
                                    lambda:{'reference':self.ref(v),'value':show(v),'wrong_kind':True})
                        return v,list(key)
                m,p=x[1],y[1];a,b=wn(m),wn(p);g=wn(2*(a+b+2))
                if op=='add':
                    # Proposed starts do not use Add: not a full sizing/refusal model.
                    raise Cut('not-run','add-outside-audit',key)
                w=a+b+4+4*g+(2*a if a==b else 0)
                if self.fault=='no-equal-width-surcharge' and a==b:
                    w-=2*a
                if self.fault=='always-equal-width-surcharge' and a!=b:
                    w+=2*max(a,b)
                if self.fault=='underquote-width-difference' and a!=b:
                    w-=1
                if self.fault=='wrong-compare-index-width':
                    w=a+b+4+4*wn(a+b+2)+(2*a if a==b else 0)
                if self.fault=='use-early-exit-debit' and a==b and m!=p:
                    w-=2*(max(0, (m^p).bit_length()-1))
                def stage():
                    if a==b:
                        digit=None if m==p else (m^p).bit_length()-1
                        rel=(m>p)-(m<p)
                        ev={'kind':'digits','first_difference':digit,'higher_equal':a if digit is None else a-digit-1}
                        if self.fault=='omit-digit-witness':
                            ev=None
                        if self.fault=='compare-low-first' and m!=p:
                            diff=(m^p)&-(m^p)
                            lo=diff.bit_length()-1
                            rel=((m>>lo)&1)-((p>>lo)&1)
                        if self.fault=='equal-width-assume-equal':
                            rel=0
                        if self.fault=='zero-one-equal' and a==1:
                            rel=0
                    else:
                        rel=(a>b)-(a<b)
                        ev={'kind':'widths','left':a,'right':b}
                        if self.fault=='reverse-width-order':
                            rel=-rel
                        if self.fault=='scan-when-widths-differ':
                            ev['unexpected_payload_read']=True
                    if self.fault=='reverse-order-ordinal':
                        rel=-rel
                    payload=('natural',0) if self.fault=='nonempty-compare-payload' else EMPTY
                    if self.fault=='compare-result-option':
                        v=('case','option',2,rel+1 if rel<1 else 1,EMPTY)
                    else:
                        v=('case','order',3,rel+1,payload)
                    result.append(v)
                    ref=self.ref(v)
                    origin=self.ref(payload) if self.fault!='wrong-compare-payload-origin' else 'fresh-not-admitted'
                    return {'reference':ref,'value':show(v),'witness':ev,'payload_origin':origin}
                result=[]
                c=2
                if self.fault=='result-bound-charged-as-construction':
                    c=3
                if self.fault=='discount-compare-content-hit':
                    ordinal=(m>p)-(m<p)+1
                    if ('case','order',3,ordinal,EMPTY) in self.intern:
                        c=0
                self.charge('compare',key,activation,(w,c),src,stage)
                return result[0],list(key)
            raise Cut('not-run','operation-not-modeled',key,operation=k)

    def run(self):
        grounds,label=self.grounds()
        if grounds:
            kind='pre-entry' if len(grounds)==1 else 'tool-error'
            if grounds[0]['code'] in ('structural-operand-screen','invalid-scope'):
                kind='tool-error'
            return {'status':kind,'grounds':grounds,'commits':0}
        try:
            k=self.evkey(self.entry,self.entry_site)
            v=self.pool[label]
            self.charge('entry',k,1,(1,0),{'admitted_reference':label},lambda:{'reference':self.ref(v),'value':show(v)})
            e=self.defs[self.entry]
            env={f'{self.entry}.{e["parameters"][0]}':(v,list(k))}
            vv,source=self.eval(self.entry,e['root'],env,1,1,True)
            outcome={'kind':'return','result':show(vv),'notation':flat(vv),'origin':source}
        except Cut as exc:
            outcome=exc.out
        m=self.selected
        if self.fault=='zero-on-later-stop' and m and outcome['kind']!='return':
            m=None
        if self.fault=='sample-final-after-commit' and m:
            m={**m,'available':self.balance[:]}
        if m is None:
            if self.fault=='invent-selected-unreached-quote' and not any(tuple(e['key'])==self.select for e in self.events):
                self.struct('invented-quote',self.select,self.activation)
            d=[0,0]
            if self.fault=='last-paid-as-selected':
                for e in reversed(self.events):
                    if e['terminal']=='commit':
                        d=e['debit']
                        break
            m=dict(debit=d,available=self.balance[:],kind='admitted-end')
        obs=None
        if outcome['kind']=='return':
            obs={'return':outcome['result']}
        elif outcome['kind']=='allowance-stop':
            obs={'stop':outcome['reason']}
        elif outcome['kind']=='host-stop':
            obs={'host_stop':outcome['cause']}
        if obs is not None and self.observer=='linked-exact':
            obs={**obs,'selected_debit':m['debit'],'available':m['available']}
        paid=[x for x in self.events if x['terminal']=='commit']
        return dict(status=outcome['kind'],outcome=outcome,projection=obs,settled=self.balance,
                    commits=len(paid),paid_kinds=dict(Counter(x['kind'] for x in paid)),
                    activation_count=self.activation,max_modeled_frames=self.max_frames,
                    selected=m if self.observer=='linked-exact' else None,
                    events=self.events,structures=self.structure,order=self.order,notes=sorted(self.notes))

def run_all(a, f=''):
    return [{k:d[k] for k in ('batch','start')} | {
            'program':d['context']['program'],
            'ordinary':Desk(d,'ordinary',f).run(),
            'linked-exact':Desk(d,'linked-exact',f).run()}
            for d in a]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('input',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('--fault',default='')
    a=ap.parse_args()
    docs=json.loads(a.input.read_text(encoding='utf-8'))
    out=run_all(docs,a.fault)
    write(a.output,out)
    outc=Counter(x['ordinary']['status'] for x in out)
    print(f'{len(out)} starts / {2*len(out)} fresh purchases: {dict(outc)}')
if __name__=='__main__':
    main()
