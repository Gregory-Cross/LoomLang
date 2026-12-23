"""Own transport: page notation of the sheet -> E3 start document, and one run of main's evaluator. Used by judge.py and shelf checks."""
import json,re,subprocess
class Bad(Exception): pass
def parse(text):
    """Strict reader of the sheet's notation. Names ending in .b0 are payload binders."""
    entry=None;const={};defs={};cur=None
    for n,line in enumerate(text.splitlines(),1):
        s=line.split('#')[0].strip()
        if not s: continue
        def bad(w): raise Bad(f'line {n}: {w}: {s}')
        if cur is None:
            if m:=re.fullmatch(r'entry (\w+)',s): entry=m[1]
            elif m:=re.fullmatch(r'const (\w+) (\d+)',s):
                if m[1] in const or int(m[2]) in const.values(): bad('constant twice')
                const[m[1]]=int(m[2])
            elif m:=re.fullmatch(r'def (\w+)\(([\w, ]*)\) root (\w+)',s):
                if m[1] in defs: bad('definition twice')
                cur=defs[m[1]]={'parameters':[p.strip() for p in m[2].split(',') if p.strip()],'root':m[3],'sites':{}};name=m[1]
            else: bad('not understood')
            continue
        if s=='end': cur=None; continue
        m=re.fullmatch(r'(\w+) = (.*)',s)
        if not m: bad('not understood')
        site,e=m[1],m[2]
        if site in cur['sites']: bad('site twice')
        L=lambda t:[a.strip() for a in t.split(',')] if t.strip() else []
        if q:=re.fullmatch(r'read (\w+(?:\.b\d+)?)',e): v=['local',name+'.'+q[1]]
        elif q:=re.fullmatch(r'literal (\w+)',e): v=['literal',q[1]]
        elif q:=re.fullmatch(r'(add|sub|compare)\((\w+) *, *(\w+)\)',e): v=['prim',q[1],[q[2],q[3]]]
        elif q:=re.fullmatch(r'(get|let)\((\w+) *, *(\w+)\)',e): v=[q[1],q[2],q[3]]
        elif q:=re.fullmatch(r'length\((\w+)\)',e): v=['length',q[1]]
        elif q:=re.fullmatch(r'tuple\(([\w, ]*)\)',e): v=['tuple',L(q[1])]
        elif q:=re.fullmatch(r'make\((\w+) *, *(\d+) *, *(\w+)\)',e): v=['case',q[1],int(q[2]),q[3]]
        elif q:=re.fullmatch(r'call (\w+)\(([\w, ]*)\)',e): v=['call',q[1],L(q[2])]
        elif q:=re.fullmatch(r'choose\((\w+) *, *(\w+) *, *(.*)\)',e):
            arms=[];els=None
            for a in L(q[3]):
                k,_,t=a.partition(':');t=t.strip()
                if k.strip()=='else': els=None if t=='-' else t
                elif k.strip().isdigit(): arms.append([int(k),t])
                else: bad('arm')
            v=['case_of',q[1],q[2],arms,els]
        else: bad('not understood')
        cur['sites'][site]=v
    if cur is not None: raise Bad('no end')
    if entry not in defs: raise Bad('no entry')
    return {'entry':entry,'definitions':defs},const
def doc(program,const,value,W,C,name='t',decl=()):
    """value: nat, list (tuple) or ('case',choice,count,j,payload)."""
    pool={};by={}
    def put(v):
        k=json.dumps(v)
        if k in by: return by[k]
        if type(v) is int: node=v
        elif type(v) is list: node=['tuple',[put(x) for x in v]]
        else: node=['case',v[1],v[2],v[3],put(v[4])]
        l='u%d'%len(pool);pool[l]=node;by[k]=l;return l
    root=put(value)
    for c,x in const.items():
        k=json.dumps(x)
        if k in by: # content unique in a pool: rename the literal
            old=by[k];pool={(c if a==old else a):b for a,b in pool.items()}
            fix=lambda l:c if l==old else l
            for a,b in pool.items():
                if type(b) is list: pool[a]=['tuple',[fix(z) for z in b[1]]] if b[0]=='tuple' else b[:4]+[fix(b[4])]
            root=fix(root);by={a:fix(b) for a,b in by.items()}
        else: pool[c]=x;by[k]=c
    e=program['entry']
    return {'batch':'R','start':name,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':root},'offered':['h'],'grant':{'W':W,'C':C},'declarations':[list(d) for d in decl],'program':program,'selection':[e,'entry',1],'builtin_pool':[]}
def run(ev,d,limit=20):
    b=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode()
    p=subprocess.run([ev,d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=limit)
    if p.returncode: return {'refused':p.stderr.decode('utf-8','replace').strip()},None
    ls=p.stdout.splitlines();end=json.loads(ls[-1])
    if end['kind']!='public-projection': return {'refused':end},None
    e=end['projection']
    paid=next((json.loads(l)['committed_pair'] for l in reversed(ls[:-1]) if b'"committed_pair"' in l),None)
    return {k:e[k] for k in ('result','stop','failure') if k in e},paid
def text(v):
    if type(v) is int: return str(v)
    if type(v) is list: return '⟨'+','.join(map(text,v))+'⟩'
    return f'{v[1]}.{v[3]}({text(v[4])})'
def same(r,v):
    """result of the projection (an int, or the printed text) equals the value v"""
    return r==v if type(v) is int else str(r).replace(' ','')==text(v)
