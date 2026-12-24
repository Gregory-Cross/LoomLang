import sys,pickle,collections,re,json
sys.path.insert(0,'old'); import run_sheet as r
res=pickle.load(open('corpus.pkl','rb')); c=collections.Counter(); ex={}
for suite,n,o,b,a,key,rc,out,err in res:
    if b is None: continue
    s=dict(timed_out=False,stdin_complete=True,exit=rc,record=dict(bytes=len(out)),stderr=dict(bytes=len(err)))
    L=r.Lines(b,o)
    for l in out.splitlines(True): L.accept(l)
    last=err.rstrip(b'\r\n').rsplit(b'\n',1)[-1]
    ref=bool(re.match(rb'(?i)^(?:document (?:refused|error)(?:\b|:)|refused document\b|program: .+ at /.*|program: the start has [0-9]+ pre-entry faults)',last))
    e=r.ending(s,L,ref); kind=json.loads(out.splitlines()[-1])['kind'] if out else ''
    try: prof=json.loads(b)['context']['descriptors']['profile']
    except Exception: prof='?'
    k=(prof,rc,kind,e,L.error if e=='incomplete' else None, r.key_for(b)==key); c[k]+=1; ex[k]=(n,o,err[:110])
for k,v in sorted(c.items(),key=str):
    print('BAD ' if k[3]=='incomplete' else 'ok  ',v,k,ex[k] if k[3]=='incomplete' or not k[5] else '')
