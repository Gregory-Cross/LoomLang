"""Which starts notice which planted fault? usage (a - leaves the evaluator variants out): faults.py AUTHOR_FOLDER VARIANTS_FOLDER|- [N_AUTHOR]
Sets: A = the author's distinct starts (ordinary), B = my 49 + 10. Readers: a faulty reading of a record that is
known to be right; a start notices when the faulty answer differs from the structural one. Evaluator variants:
a start notices when exit or stdout differs from the reference."""
import sys,base64,lzma,unicodedata,re,os,collections
import subset; from subset import *
from concurrent.futures import ThreadPoolExecutor
src,var=sys.argv[1:3]; lim=int(sys.argv[3]) if len(sys.argv)>3 else None
def author():
    ix=json.load(open(src+'/ARCHIVE-INDEX.json')); get=lambda n:lzma.decompress(base64.b64decode(b''.join(open(src+'/'+c,'rb').read().strip() for c in ix[n]['chunks'])))
    plan={r['id']:r for n in('plan','supp_plan') for r in map(json.loads,filter(None,get(n).split(b'\n')))}
    b=get('name_records'); i=0; Z={'entry_definition':'ZZTopSafe','definition':'ZZDefSafe','parameter':'ZZParamSafe','choice':'ZZChoiceSafe','site':'ZZSiteSafe','variable':'ZZVarSafe'}
    base={}
    for k in('success','unmatched'): base[k]=open(src+'/baseline/baseline-%s-ordinary.jsonl'%k,'rb').read()
    while i<len(b):
        j=b.index(b'\n',i); h=json.loads(b[i:j]); i=j+1; inp=b[i:i+h['input_bytes']]; i+=len(inp); so=b[i:i+h['stdout_bytes']]; i+=len(so)+h['stderr_bytes']
        if h['observer']=='ordinary': r=plan[h['id']]; yield h['id'],inp,so,(base[r['kind']],{Z[r['role']]:r['name']}) if not r.get('builtin') and so and kind(0,so,b'')!='pre-entry' else None
MARKS={k:'zQ%s0Qz'%k for k in 'efpqskvclzhbaxu'}
def mine():
    A=admitted(); G={'cut-hold':(12,200),'cut-c':(200,1)}
    for d in A:
        raw=enc(d); so=run_raw(raw,'ordinary')[1]; t=d['start']; tw=None
        if t in NAMES and t!='order-of-keys':
            host=isinstance(d['context']['schedule'],dict); m=small({k:MARKS[k] for k in MARKS},'x',grant=(d['grant']['W'],d['grant']['C']),host=host); m['start']=t
            names={MARKS[k]:v for k,v in {**R,**dict(admission='',),**NAMES[t]}.items() if k in MARKS}
            # context texts and cause have several neutral values
            if 'x' not in NAMES[t]:
                for k,v in(('admission','A0'),('admission_map','M'),('build','B0'),('program','P')): m['context'][k]=v
                m['context']['descriptors'].update(canonical='K0',hash='H0')
            if host and 'u' not in NAMES[t]: m['context']['schedule']['cause']='cut'
            tw=(run_raw(enc(m),'ordinary')[1],names)
        yield t,raw,so,tw
    for d in refused(): raw=enc(d); c,so,se=run_raw(raw,'ordinary'); yield d['start'],raw,so,None
DEF={MARKS[k]:R.get(k,'') for k in MARKS}
def allv(x,f,p=()):
    if isinstance(x,dict):
        for k,v in x.items(): f('key',k,p,x); allv(v,f,p+(k,))
    elif isinstance(x,list):
        f('list',x,p,None)
        for v in x: allv(v,f,p+('*',))
    elif isinstance(x,str): f('str',x,p,None)
def names_in(rs):
    s=set(); [allv(r,lambda t,v,p,x: t in('str','key') and s.add(v)) for r in rs]; return s
def refs(rs):
    s={}
    def f(t,v,p,x):
        if t=='key' and v in('reference','obtained_reference','argument_reference','subject_reference'): s[dump(x[v])]=x[v]
    [allv(r,f) for r in rs]; return list(s.values())
def member(rs,key,skip=('choices','head_coverage')):
    n=[0]
    def f(t,v,p,x):
        if t=='key' and v==key and p[-1:] and p[-1] not in skip or t=='key' and v==key and not p: n[0]+=1
    [allv(r,f) for r in rs]; return n[0]
def binders(rs,shape):
    s=set()
    def f(t,v,p,x):
        if t=='key' and v=='binder': s.add((x[v],'branch' if 'branch_position' in x else 'rule' if 'rule' in x else 'let' if 'let_site' in x else 'parameter') if shape else x[v])
    [allv(r,f) for r in rs]; return len(s)
phases=lambda rs,w:sum(1 for r in rs for f in r.get('fragments',[]) if f.get('phase')==w)
def readers(raw,rs,tw):
    """name -> (faulty answer, structural answer)"""
    last=rs[-1] if rs else {}; pj=last.get('projection',{}); L=raw.split(b'\n')[:-1]; q=lambda w:sum(json.dumps(w).encode() in l for l in L)
    y={}
    if tw:
        neu,m=tw; ok=write(rs)==raw
        inv={v:k for k,v in m.items() if v and v!=DEF.get(k)}; keep={k:v for k,v in m.items() if v==DEF.get(k) or not v}
        nt=neu.decode()
        for k,v in keep.items(): nt=nt.replace(k,v)
        neu=write([json.loads(x) for x in nt.split('\n') if x]); m={k:v for k,v in m.items() if k not in keep}
        def back(b,quoted):
            s=b.decode()
            for v,k in inv.items(): s=s.replace('"'+v+'"','"'+k+'"') if quoted else s.replace(v,k)
            return s.encode()
        fwd=neu.decode()
        for k,v in m.items(): fwd=fwd.replace(k,v)
        right=write([json.loads(x) for x in fwd.split('\n') if x])==raw
        y['R01 renames back by text']=(set(back(raw,0).split(b'\n'))==set(neu.split(b'\n')),right)
        def vals(x):
            if isinstance(x,str): return inv.get(x) or '.'.join(inv.get(c,c) for c in x.split('.'))
            if isinstance(x,list): return [vals(v) for v in x]
            if isinstance(x,dict): return {vals(k):vals(v) for k,v in x.items()}
            return x
        try: z=canon([vals(r) for r in rs])
        except Exception: z=None
        y['R02 renames back every equal value']=(z==canon(rows(neu)),right)
        def order(x):
            if isinstance(x,dict): return {k:order(x[k]) for k in sorted(x,key=lambda k:DEF.get(k,k).encode())}
            return [order(v) for v in x] if isinstance(x,list) else x
        f3=b''.join(enc(order(r))+b'\n' for r in rows(neu)).decode()
        for k,v in m.items(): f3=f3.replace(k,v)
        y['R03 renames forward, keeps key order']=(f3.encode()==raw,right)
    F=lambda x:isinstance(x,list) and len(x)==2 and x[0]=='formed'
    y['R04 "formed" in the line = a fresh value']=(q('formed')>0,any(F(x) for x in refs(rs)))
    y['R05 "natural-zero" in the line = catalogue zero']=(q('natural-zero')>0,any(x==['canonical','natural-zero'] for x in refs(rs)))
    y['R06 "none" in the line = reserved none']=(sum(b'"none"' in l for l in L)>0,b'["builtin","none"]' in raw)
    y['R07 any key interned = a formation']=(raw.count(b'"interned":'),member(rs,'interned'))
    y['R08 word WorkHold = a work hold']=(q('WorkHold')>0,phases(rs,'WorkHold')>0)
    y['R09 word HostStop = interrupted']=(q('HostStop')>0,phases(rs,'HostStop')>0)
    y['R10 word "stop" in the last line = no result']=(b'"stop"' in L[-1] if L else False,'stop' in pj)
    y['R11 text lines by splitlines()']=(len(raw.decode().splitlines()),len(L))
    if isinstance(pj.get('result'),str):
        t=pj['result']; y['R12 printed value read with \\w names']=(bool(re.fullmatch(r'(?:[⟨⟩(),]|\d+|\w+\.\d+(?=\())*',t)),True)
    f=refs(rs); y['R14 reference compared by str()']=(len({str(x) for x in f}),len(f)); y['R15 reference compared by joined text']=(len({','.join(map(str,x)) if isinstance(x,list) else x for x in f}),len(f))
    y['R16 numeral label read as a number']=(sum(isinstance(x,str) and x.isdigit() for x in f),0)
    y['R17 label nat:n taken for an inner natural id']=(sum(isinstance(x,str) and x.startswith('nat:') for x in f),0)
    y['R18 binder known by its written name']=(binders(rs,0),binders(rs,1))
    n=names_in(rs); y['R19 names compared after normalization']=(len({unicodedata.normalize('NFC',x) for x in n}),len(n)); y['R21 names trimmed']=(len([x for x in n if x!=x.strip()]),0)
    y['R22 empty name read as absent']=(sum(1 for r in rs if not(r.get('batch') and r.get('start') and all(r.get('start_context',{}).get('choices',{'a':1})))) ,0)
    k16=[0]
    def g(t,v,p,x):
        if t=='key' and x is not None and v==next(iter(x)) and list(x)!=sorted(x,key=lambda s:s.encode('utf-16-be')): k16[0]+=1
    [allv(r,g) for r in rs]; y['R23 keys sorted by UTF-16 units']=(k16[0],0)
    y['R24 script object loses __proto__']=(raw.count(b'"__proto__":'),0)
    y['R25 more than 255 bytes cut']=(max([len(x.encode()) for x in n if '⟨' not in x and '(' not in x] or [0])>255,False)
    return y
T=collections.OrderedDict(); sets={'A':list(author())[:lim],'B':list(mine())}
for s,xs in sets.items():
    for t,raw,so,tw in xs:
        if not so: continue
        for k,(a,b) in readers(so,rows(so),tw).items(): T.setdefault(k,{'A':[],'B':[]}); a!=b and T[k][s].append(t)
bad=[t for s in sets for t,raw,so,tw in sets[s] if tw and not readers(so,rows(so),tw)['R01 renames back by text'][1]]
print('starts whose record differs from the renamed neutral record:',bad or 0,'| checked',{s:sum(x[3] is not None for x in sets[s]) for s in sets})
keys=lambda xs:collections.Counter(json.loads(r)['batch']+'/'+json.loads(r)['start'] for _,r,_,_ in xs)
print('distinct purchase keys / starts: author',len(keys(sets['A'])),'/',len(sets['A']),' mine',len(keys(sets['B'])),'/',len(sets['B']))
ref={(s,t):run_raw(raw,'ordinary')[:2] for s in sets for t,raw,so,tw in sets[s]}
for v in sorted(os.listdir(var)) if var!='-' else []:
    exe=f'{var}/{v}/evaluator'; k=v
    T[k]={'A':[],'B':[]}
    for s in sets:
        with ThreadPoolExecutor(2) as ex:
            for t,x in ex.map(lambda z:(z[0],run_raw(z[1],'ordinary',exe=exe)[:2]),sets[s]):
                if x!=ref[s,t]: T[k][s].append(t)
print('%-52s %6s %4s  examples of mine'%('planted fault','author','mine'))
for k,z in T.items(): print('%-52s %6d %4d  %s'%(k,len(z['A']),len(z['B']),', '.join(z['B'][:4])))
need={k for k,z in T.items() if z['A']}; print('caught by the author\'s set',len(need),'by mine',sum(bool(z['B']) for z in T.values()),'of',len(T),'| caught by the author only:',[k for k in need if not T[k]['B']])
