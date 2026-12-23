"""Bounded independent desk checker for E3 a3a document/ground distinction.
Not production parser; diagnostic predicate labels, never installed bytes.
"""
import json,re,sys,hashlib
from collections import Counter
from pathlib import Path

class Bad(Exception): pass
def demand(cond,code):
    if not cond: raise Bad(code)
def nat(x): return type(x) is int and x>=0
def string(x): return isinstance(x,str)
def seq(x): return isinstance(x,list)
def obj(x): return isinstance(x,dict)
def ident(x): return string(x) and bool(x) and '.' not in x
def fields(x,required,optional=()):
    demand(obj(x),'D-OBJECT')
    demand(set(x)<=set(required)|set(optional),'D-UNKNOWN-MEMBER')
    demand(set(required)<=set(x),'D-MISSING-MEMBER')
def arr(x,n): demand(seq(x) and len(x)==n,'D-SHAPE')
def strs(x): return seq(x) and all(map(string,x))
def decode(raw):
    demand(len(raw)<=8192,'CAPPED')
    try: s=raw.decode('utf-8','strict')
    except UnicodeDecodeError: raise Bad('D-UTF8')
    # A scanner separate from Python's JSON parser checks the edition's narrower tokens.
    i=0; depth=0
    while i<len(s):
        c=s[i]
        if c=='"':
            i+=1
            while i<len(s) and s[i]!='"':
                demand(s[i]!='\\','D-ESCAPE')
                demand(ord(s[i])>=32,'D-CONTROL')
                i+=1
            demand(i<len(s),'D-JSON')
            i+=1
        elif c in '[{':
            depth+=1;demand(depth<=64,'D-OPEN-LIMIT');i+=1
        elif c in ']}':
            depth-=1;i+=1
        elif c in ' :,\t\n\r':i+=1
        elif s.startswith('null',i): i+=4
        elif c.isascii() and c.isdigit():
            j=i+1
            while j<len(s) and s[j].isascii() and s[j].isdigit():j+=1
            demand(j==i+1 or c!='0','D-NUMERAL')
            demand(j==len(s) or s[j] in ' \t\n\r,]}','D-NUMERAL')
            i=j
        elif c in '-.':raise Bad('D-NUMERAL')
        else:raise Bad('D-TOKEN')
    def pairs(xs):
        d={}
        for k,v in xs:
            demand(k not in d,'D-DUP-MEMBER');d[k]=v
        return d
    try:return json.loads(s,object_pairs_hook=pairs)
    except (ValueError,RecursionError):raise Bad('D-JSON')

def model(d,observer='linked-exact'):
    top=('batch','start','context','pool','admissions','offered','grant','declarations','program','selection','builtin_pool')
    fields(d,top)
    demand(string(d['batch']) and string(d['start']),'D-LABEL-TYPE')
    c=d['context']
    fields(c,('admission','admission_map','build','descriptors','export','program','schedule','scope'))
    demand(all(string(c[k]) for k in ('admission','admission_map','build','export','program','scope')),'D-CONTEXT-TYPE')
    fields(c['descriptors'],('canonical','hash','profile'))
    demand(all(map(string,c['descriptors'].values())),'D-DESCRIPTOR-TYPE')
    demand(c['descriptors']['profile']=='a3a-pair','OUTSIDE-PROFILE')
    demand(c['export']=='b','D-EXPORT');demand(c['scope']=='serial-root','D-SCOPE')
    fields(d['grant'],(),('W','C'))
    demand(all(map(nat,d['grant'].values())),'D-GRANT-TYPE')
    def selection(sel):
        demand(seq(sel) and len(sel)==3 and string(sel[0]) and string(sel[1]) and nat(sel[2]),'D-SELECTION')
    selection(d['selection'])
    demand(strs(d['offered']) and len(d['offered'])==1,'D-OFFERED')
    demand(obj(d['admissions']) and all(map(string,d['admissions'].values())),'D-ADMISSION-SHAPE')
    demand(strs(d['builtin_pool']),'D-RESERVED-SHAPE')
    pool=d['pool']; demand(obj(pool),'D-POOL-SHAPE')
    # Structural validity: all catalogue labels, even off root.
    for k,v in pool.items():
        if nat(v):continue
        demand(seq(v) and len(v)>0,'D-POOL-ENTRY')
        t=v[0]
        if t=='natural':
            arr(v,3);w,s=v[1:]
            demand(nat(w) and w>0 and string(s) and len(s)==w and set(s)<=set('01') and (w==1 or s[-1]=='1'),'D-BINARY')
        elif t=='tuple':
            arr(v,2);demand(strs(v[1]),'D-POOL-ENTRY')
        elif t=='case':
            arr(v,5);demand(string(v[1]) and nat(v[2]) and nat(v[3]) and string(v[4]),'D-POOL-ENTRY')
        else:raise Bad('D-POOL-ENTRY')
    def children(v):
        if nat(v) or v[0]=='natural':return []
        return v[1] if v[0]=='tuple' else [v[4]]
    memo={};active=set()
    def value(k):
        demand(k in pool,'D-POOL-REFERENCE')
        if k in memo:return memo[k]
        demand(k not in active,'D-POOL-CYCLE');active.add(k);v=pool[k]
        if nat(v): res=('n',v)
        elif v[0]=='natural':res=('n',int(v[2][::-1],2))
        elif v[0]=='tuple':res=('t',tuple(value(t) for t in children(v)))
        else:res=('c',v[1],v[2],v[3],value(v[4]))
        active.remove(k);memo[k]=res;return res
    for k in pool:value(k)
    demand(len(set(memo.values()))==len(memo),'D-POOL-CONTENT')
    for t in d['admissions'].values(): demand(t in pool,'D-ADMISSION-REFERENCE')
    for t in d['builtin_pool']: demand(t in pool,'D-RESERVED-REFERENCE')
    decl=d['declarations']; ps=list(decl.items()) if obj(decl) else decl
    demand(seq(ps),'D-DECLARATION-SHAPE')
    for p in ps:
        demand(isinstance(p,(list,tuple)) and len(p)==2 and string(p[0]) and nat(p[1]),'D-DECLARATION-SHAPE')
        demand(not any(q in p[0] for q in '.,()⟨⟩'),'D-CHOICE-NAME')
    # Whole syntax validation including off-call-graph definitions.
    pr=d['program'];fields(pr,('entry','definitions'))
    defs=pr['definitions'];entry=pr['entry'];demand(string(entry) and obj(defs) and entry in defs,'D-ENTRY')
    for f,df in defs.items():
        demand(ident(f),'D-DEFINITION-NAME');fields(df,('parameters','sites'),('root','rules'))
        demand(('root' in df) != ('rules' in df),'D-ROOT-OR-RULES')
        names=df['parameters'];sites=df['sites']
        demand(seq(names) and all(map(ident,names)) and all(p!='entry' for p in names),'D-PARAMETER-NAME')
        demand(len(set(names))==len(names),'D-PARAMETER-DUPLICATE')
        demand(obj(sites) and all(ident(s) and s!='entry' for s in sites),'D-SITE-NAME')
        demand(set(names).isdisjoint(sites),'D-PARAMETER-SITE')
        demand('root' not in df or string(df['root']),'D-CHILD')
        demand('rules' not in df or seq(df['rules']),'D-RULE-SHAPE')
    demand('root' in defs[entry] and len(defs[entry]['parameters'])==1,'D-ENTRY')
    literals=[]; written=[];heads=[]
    for f,df in defs.items():
        sites=df['sites'];params=df['parameters'];seen=set()
        def child(s):
            demand(string(s) and s in sites,'D-CHILD')
        def walk(s,scope):
            child(s);demand(s not in seen,'D-TREE');seen.add(s);n=sites[s]
            demand(seq(n) and bool(n) and string(n[0]),'D-NODE');t=n[0]
            written.append((f,s,n))
            if t in ('local','literal'):
                arr(n,2);demand(string(n[1]),'D-NODE')
                if t=='local': demand(scope.count(n[1])==1,'D-LOCAL')
                else:
                    demand(n[1] in pool,'D-LITERAL');literals.append((f,s,n[1]))
            elif t=='let':
                arr(n,3);walk(n[1],scope);walk(n[2],scope+[f+'.'+s])
            elif t=='call':
                arr(n,3);demand(string(n[1]) and n[1] in defs,'D-CALL-TARGET')
                demand(strs(n[2]) and len(n[2])>0 and len(n[2])==len(defs[n[1]]['parameters']),'D-CALL-ARITY')
                for p in n[2]:walk(p,scope)
            elif t=='tuple':
                arr(n,2);demand(strs(n[1]),'D-NODE')
                for p in n[1]:walk(p,scope)
            elif t=='case':
                arr(n,4);demand(string(n[1]) and nat(n[2]),'D-NODE');walk(n[3],scope)
            elif t=='case_of':
                arr(n,5);demand(string(n[2]) and seq(n[3]),'D-NODE')
                walk(n[1],scope)
                for i,b in enumerate(n[3]):
                    arr(b,2);demand(nat(b[0]),'D-NODE');walk(b[1],scope+[f+'.'+s+'.b'+str(i)])
                if n[4] is not None:walk(n[4],scope)
            elif t=='prim':
                arr(n,3);demand(n[1] in ('add','sub','compare'),'D-OPERATION')
                arr(n[2],2);child(n[2][0]);child(n[2][1]);walk(n[2][0],scope)
                if n[2][0]!=n[2][1]:walk(n[2][1],scope)
            elif t=='get':
                arr(n,3);walk(n[1],scope);walk(n[2],scope)
            elif t=='length':
                arr(n,2);walk(n[1],scope)
            else:raise Bad('D-OPERATION')
        if 'root' in df:walk(df['root'],[f+'.'+p for p in params])
        else:
            for i,r in enumerate(df['rules']):
                fields(r,('patterns','body'));demand(seq(r['patterns']),'D-PATTERN')
                vs=[]
                def pattern(p,parameter,depth):
                    demand(seq(p) and len(p)>0,'D-PATTERN')
                    if p[0]=='var':
                        demand(len(p)==2 and ident(p[1]),'D-PATTERN');vs.append(p[1])
                    elif p[0]=='con':
                        demand(len(p)==4 and string(p[1]) and nat(p[2]) and seq(p[3]) and len(p[3])<=1,'D-PATTERN')
                        if p[3]:pattern(p[3][0],parameter,depth+1)
                    else:raise Bad('D-PATTERN')
                for j,p in enumerate(r['patterns']):pattern(p,j+1,0)
                heads.append((f,i,r['patterns']))
                walk(r['body'],[f+'.r'+str(i)+'.'+x for x in dict.fromkeys(vs)])
        demand(seen==set(sites),'D-DISCONNECTED')
    def classify(sel):
        f,s,v=sel
        if f not in defs:return 'unknown-occurrence'
        if s=='entry':return None if f==entry else 'structural-selection'
        if s not in defs[f]['sites']:return 'unknown-occurrence'
        if defs[f]['sites'][s][0] in ('let','case_of'):return 'structural-selection'
        return None
    schedule=c['schedule']
    if schedule!='no-external-interruption':
        fields(schedule,('selection','after','cause'));selection(schedule['selection'])
        demand(schedule['after'] in ('before-quote','hold','commit') and string(schedule['cause']),'D-SCHEDULE')
        demand(schedule['selection'][2]>0 and classify(schedule['selection']) is None,'D-SCHEDULE-TARGET')
    g=[]
    def add(cause):g.append(cause)
    if set(d['grant'])!={'W','C'}:add('missing-required-grant')
    if observer=='linked-exact':
        sel=d['selection']
        if sel[2]==0:add('visit-zero')
        z=classify(sel)
        if z:add(z)
    handle=d['offered'][0]
    if handle not in d['admissions']:add('unadmitted-handle')
    built={'option':2,'order':3,'truth':2};seen=set();decls=Counter(x[0] for x in ps)
    for x,n in ps:
        if x in built:add('built-in-choice-redeclared')
        if x in seen:add('duplicate-choice-declaration')
        seen.add(x)
    counts={**built,**dict(ps)}
    def resolved(x):
        if decls[x]>1 or (x in built and decls[x]>0):return ('ambiguous',None)
        if x in counts:return ('ok',counts[x])
        return ('missing',None)
    def root_walk(p):
        v=pool[p]
        if not nat(v) and v[0]=='case':
            mode,ns=resolved(v[1])
            if mode=='missing' or (mode=='ok' and ns!=v[2]):add('choice-descriptor-outside-program')
            if v[3]>=v[2]:add('root-case-number-out-of-range')
        for p2 in children(v):root_walk(p2)
    if handle in d['admissions']:root_walk(d['admissions'][handle])
    for _,_,t in literals:root_walk(t)
    for t in d['builtin_pool']:root_walk(t)
    def tag(x,j,kind):
        mode,n=resolved(x)
        if mode=='missing':add('undeclared-'+kind+'choice')
        elif mode=='ok' and j>=n:add('pattern-alternative-out-of-range' if kind else 'case-number-out-of-range')
    for f,s,n in written:
        if n[0]=='case':tag(n[1],n[2],'')
        elif n[0]=='case_of':
            add('missing-operation-row');mode,cnt=resolved(n[2])
            if mode=='missing':add('undeclared-analysis-choice')
            used=set()
            for j,_ in n[3]:
                if j in used:add('duplicate-branch-number')
                used.add(j)
                if mode=='ok' and j>=cnt:add('branch-number-out-of-range')
            if mode=='ok' and n[4] is None and len([j for j in used if j<cnt])<cnt:add('incomplete-case-coverage')
    for f,df in defs.items():
        if 'rules' in df:
            add('missing-operation-row')
            if not df['rules']:add('empty-rule-definition')
    for f,i,ps in heads:
        if len(ps)!=len(defs[f]['parameters']):add('rule-head-arity')
        used=set()
        def pg(p):
            if p[0]=='var':
                if p[1] in used:add('duplicate-pattern-variable')
                used.add(p[1])
            else:
                tag(p[1],p[2],'pattern-')
                for c in p[3]:pg(c)
        for p in ps:pg(p)
    return ('admitted' if not g else 'pre-entry' if len(g)==1 else 'multiple', sorted(g))

def check(raw,observer='linked-exact',frame='document'):
    try:
        if frame=='lf-eof':
            demand(bool(raw) and raw.endswith(b'\n'),'D-FRAMING')
            raw=raw[:-1]
            demand(not raw.endswith(b'\n'),'D-FRAMING') # exact one final LF model
        return model(decode(raw),observer)
    except Bad as e:return ('outside' if str(e) in ('OUTSIDE-PROFILE','CAPPED') else 'document-error',[str(e)])
    except RecursionError:return ('outside',['CAPPED'])
