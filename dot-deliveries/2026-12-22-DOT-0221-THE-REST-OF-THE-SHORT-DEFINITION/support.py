"""Shared typed fixture decoding and structural admission (not an oracle for E3 bytes)."""
import json
EMPTY=('t',())
NONE=('c','option',0,EMPTY)
BUILTIN={'option':2,'order':3,'truth':2}
class Outside(Exception): pass

def js(x):
    if isinstance(x, (tuple,list)):return [js(v) for v in x]
    if isinstance(x,dict):return {k:js(v) for k,v in x.items()}
    return x

def show(x):
    if type(x) is int:return x
    if x[0]=='t':return '⟨'+','.join(str(show(y)) for y in x[1])+'⟩'
    return f'{x[1]}.{x[2]}({show(x[3])})'

def kids(n):
    op=n[0]
    if op in ('local','literal'):return []
    if op in ('call','tuple','prim'):return n[1 if op=='tuple' else 2]
    if op=='case':return [n[3]]
    if op=='case_of':return [n[1]]+[x[1] for x in n[3]]+([] if n[4] is None else [n[4]])
    if op in ('let','get','length'):return n[1:]
    raise Outside('unknown form '+op)

def origin(p):
    return p if type(p) is int else p[-1]

def decode(doc,observer='linked-exact',guard=False):
    """Bounded mathematical resolved-document screen; no byte parser or authentic receipts."""
    defs=doc['program']['definitions'];top=doc['program']['entry']
    if top not in defs or len(defs[top]['parameters'])!=1 or 'root' not in defs[top]:raise Outside('plain unary entry')
    profile=doc['context']['descriptors']['profile']
    if profile not in ('a3a-pair','a3b-pair','guard-trial'):raise Outside('profile')
    if guard!=(profile=='guard-trial'):raise Outside('guard route')
    if any(k in doc for k in ('admission_mode','rule_mode','guard_mode','reading','result_maps','statement','fixture_key')):raise Outside('extra mode')
    if len(doc['offered'])!=1:raise Outside('offered arity')
    choices=dict(BUILTIN);bad=set();grounds=[]
    def ground(c,*l):grounds.append([c,*js(l)])
    dec=doc['declarations'];dec=list(dec.items()) if isinstance(dec,dict) else dec
    for i,(s,c) in enumerate(dec):
        if s in choices:
            ground('built-in-choice-redeclared' if s in BUILTIN else 'duplicate-choice-declaration',i,s);bad.add(s)
        else:choices[s]=c
    for s in bad:choices.pop(s,None)
    if not all(k in doc['grant'] for k in ('W','C')):ground('missing-required-grant')
    handle=doc['offered'][0]
    if handle not in doc['admissions']:ground('unadmitted-handle',handle)
    if observer=='linked-exact':
        f,o,v=doc['selection']
        if v==0:ground('visit-zero',f,o,v)
        if f not in defs or o!='entry' and o not in defs[f]['sites']:ground('unknown-occurrence',f,o,v)
        elif o=='entry' and f!=top or o!='entry' and defs[f]['sites'][o][0] in ('let','case_of'):ground('structural-selection',f,o,v)
    raw=doc['pool'];memo={};active=set()
    def val(k):
        if k in memo:return memo[k]
        if k not in raw or k in active:raise Outside('catalogue reference/cycle')
        active.add(k);r=raw[k]
        if type(r) is int and r>=0:v=r
        elif r[0]=='natural':
            w,s=r[1:];assert type(w) is int and w==len(s)>0 and set(s)<=set('01') and (s[-1]=='1' or s=='0')
            v=int(s[::-1],2)
        elif r[0]=='tuple':v=('t',tuple(val(i) for i in r[1]))
        elif r[0]=='case':v=('c',r[1],r[3],val(r[4]))
        else:raise Outside('value kind')
        active.remove(k);memo[k]=v
        return v
    # Use stored count in the pre-entry check; mathematical equality only after zero grounds.
    for k in raw:val(k)
    roots=[]
    if handle in doc['admissions']:roots.append(('input',doc['admissions'][handle]))
    for f,df in defs.items():
        for o,n in df['sites'].items():
            if n[0]=='literal':roots.append((('literal',f,o),n[1]))
    roots += [('builtin',x) for x in doc.get('builtin_pool',[])]
    reachable=set();visits=0
    def path(k,p,where):
        nonlocal visits
        visits+=1
        if visits>100000:raise Outside('path cap')
        reachable.add(k);r=raw[k];p=p+[k]
        if isinstance(r,list):
            if r[0]=='case':
                tag,count,i,payload=r[1:]
                if tag not in bad and (tag not in choices or choices[tag]!=count):ground('choice-descriptor-outside-program',where,p,tag,count)
                if i>=count:ground('root-case-number-out-of-range',where,p,tag,i,count)
                path(payload,p,where)
            elif r[0]=='tuple':
                for x in r[1]:path(x,p,where)
    for where,k in roots:path(k,[],where)
    def tag(c,i,where,missing,out):
        if c in bad:return
        if c not in choices:ground(missing,where,c,i)
        elif i>=choices[c]:ground(out,where,c,i,choices[c])
    def pat(p,seen,where):
        if p[0]=='var':
            if p[1] in seen:ground('duplicate-pattern-variable',where,p[1])
            seen.add(p[1]);return
        if p[0]!='con' or len(p[3])>1:raise Outside('pattern syntax')
        tag(p[1],p[2],where,'undeclared-pattern-choice','pattern-alternative-out-of-range')
        for q in p[3]:pat(q,seen,where+[1])
    for f,df in defs.items():
        ps=df['parameters'];sites=df['sites']
        if not ps or len(set(ps))!=len(ps) or 'entry' in ps or 'entry' in sites:raise Outside('parameter/site')
        if 'rules' in df:
            if profile=='a3a-pair':ground('missing-operation-row',f,'rule-selection')
            if not df['rules']:ground('empty-rule-definition',f)
            for i,r in enumerate(df['rules']):
                if len(r['patterns'])!=len(ps):ground('rule-head-arity',f,i)
                seen=set()
                for j,p in enumerate(r['patterns']):pat(p,seen,[f,i,j+1])
        if not guard and ('conditions' in df or 'result_check' in df):raise Outside('guard fields excluded E3')
        for o,n in sites.items():
            if n[0]=='call':
                if n[1] not in defs or not n[2] or len(n[2])!=len(defs[n[1]]['parameters']):raise Outside('call arity')
                if len(n)!=3 and not guard:raise Outside('guard fields excluded E3')
            if n[0]=='case':tag(n[1],n[2],[f,o],'undeclared-choice','case-number-out-of-range')
            if n[0]=='case_of':
                if profile=='a3a-pair':ground('missing-operation-row',f,o,'analysis')
                c=n[2];seen=set();valid=set()
                if c not in bad and c not in choices:ground('undeclared-analysis-choice',f,o,c)
                for pos,(j,body) in enumerate(n[3]):
                    if j in seen:ground('duplicate-branch-number',f,o,pos,j)
                    seen.add(j)
                    if c in choices:
                        if j>=choices[c]:ground('branch-number-out-of-range',f,o,pos,j)
                        else:valid.add(j)
                if c in choices and n[4] is None and len(valid)!=choices[c]:ground('incomplete-case-coverage',f,o)
            for child in kids(n):
                if child not in sites:raise Outside('unknown child')
    # Check written scope and tree even at dead sites, with one E3 repeated-prim exception.
    if len(grounds)==0:
        for f,df in defs.items():
            sites=df['sites'];reached=set();stack=set()
            def walk(o,scope):
                if o in stack or o in reached:raise Outside('occurrence tree')
                reached.add(o);stack.add(o)
                n=sites[o];kind=n[0]
                if kind=='local' and n[1] not in scope:raise Outside('unresolved local')
                if kind=='let':
                    walk(n[1],scope);walk(n[2],scope|{f+'.'+o})
                elif kind=='case_of':
                    walk(n[1],scope)
                    for i,(_,body) in enumerate(n[3]):walk(body,scope|{f+'.'+o+'.b'+str(i)})
                    if n[4] is not None:walk(n[4],scope)
                else:
                    ch=kids(n)
                    if kind=='prim':ch=list(dict.fromkeys(ch))
                    for v in ch:walk(v,scope)
                stack.remove(o)
            if 'root' in df:walk(df['root'],{f+'.'+p for p in df['parameters']})
            else:
                def variables(p):
                    return [p[1]] if p[0]=='var' else [x for q in p[3] for x in variables(q)]
                for i,r in enumerate(df['rules']):
                    scope={f+'.r'+str(i)+'.'+x for p in r['patterns'] for x in variables(p)}
                    walk(r['body'],scope)
            if reached!=set(sites):raise Outside('disconnected site')
        # E3 B14 live screen only: traverse calls and live bodies through first all-variable head.
        if not guard:
            todo=[top];seen=set()
            while todo:
                f=todo.pop()
                if f in seen:continue
                seen.add(f);df=defs[f];sites=df['sites']
                if 'root'in df:front=[df['root']]
                else:
                    front=[]
                    for r in df['rules']:
                        front.append(r['body'])
                        if all(p[0]=='var' for p in r['patterns']):break
                checked=set()
                while front:
                    o=front.pop()
                    if o in checked:continue
                    checked.add(o);n=sites[o]
                    if n[0]=='call':todo.append(n[1])
                    if n[0] in ('prim','get','length'):
                        for x in kids(n):
                            while sites[x][0]=='let':x=sites[x][2]
                            if sites[x][0]=='case_of':return {'status':'tool-error','reason':'B14 direct analysis operand'}
                    front.extend(kids(n))
    if grounds:return {'status':'pre-entry' if len(grounds)==1 else 'tool-error','grounds':grounds,'count':len(grounds)}
    # Unique content under admitted resolved descriptors, and all naturals plus rooted compounds.
    if len(set(memo.values()))!=len(memo):raise Outside('duplicate catalogue content')
    seed={}
    for k,v in memo.items():
        if k in reachable or type(v) is int:seed[v]=('canonical','natural-zero') if v==0 else ('pool',k)
    seed.setdefault(EMPTY,('builtin','empty-tuple'));seed.setdefault(NONE,('builtin','none'))
    return {'status':'admitted','defs':defs,'top':top,'pool':memo,'seed':seed,'input':memo[doc['admissions'][handle]],'K':(doc['grant']['W'],doc['grant']['C']),'selection':tuple(doc['selection']), 'schedule':doc['context']['schedule'],'choices':choices,'guard':guard}
