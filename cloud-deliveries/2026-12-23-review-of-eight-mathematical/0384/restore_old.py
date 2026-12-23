"""Rebuilds the five original starts from the changed ones and RUN-R0.jsonl, and checks them against the digests that the
result itself records (graph_sha_sorted for the program, start_sha256 for the whole file).
python3 restore_old.py AUTHOR_FOLDER OUT_FOLDER"""
import sys, json, hashlib, pathlib
a,o=map(pathlib.Path,sys.argv[1:]); o.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
for line in (a/'RUN-R0.jsonl').read_text().splitlines():
    row=json.loads(line); d=json.loads((a/'actual-starts'/row['name']).read_text()); D=d['program']['definitions']
    for q in row['applied']:
        T=D[q['def']]['sites']; f=D[q['callee']]; s=q['site']; got={}
        def match(new,old):          # the copy against the helper: finds the arguments, removes the copy
            x=T[new]; y=f['sites'][old]
            if new!=s: del T[new]
            if y[0]=='local': got.setdefault(y[1],x); assert got[y[1]]==x; return
            def ks(e): return {'call':lambda:e[2],'prim':lambda:e[2],'tuple':lambda:e[1],'case':lambda:[e[3]],'length':lambda:[e[1]],'get':lambda:e[1:]}.get(e[0],lambda:[])()
            assert x[0]==y[0] and len(ks(x))==len(ks(y))
            for u,v in zip(list(ks(x)),ks(y)): match(u,v)
        match(s,f['root']); n=int(s[1:]); args=[]
        for i,p in enumerate(f['parameters']): t=f"s{n+1+i}"; assert t not in T; T[t]=got[q['callee']+'.'+p]; args.append(t)
        T[s]=['call',q['callee'],args]
    for q in D.values():
        if all(k[0]=='s' and k[1:].isdigit() for k in q['sites']): q['sites']=dict(sorted(q['sites'].items(),key=lambda z:int(z[0][1:])))
    g=sha(json.dumps(d['program'],separators=(',',':'),sort_keys=True,ensure_ascii=False).encode())
    fs=[(json.dumps(d,separators=x,ensure_ascii=False,indent=i)+t).encode() for x in((',',':'),(', ',': ')) for i in(None,1,2) for t in('\n','')]
    hit=[b for b in fs if sha(b)==row['original']['start_sha256']]
    (o/row['name']).write_bytes(hit[0] if hit else fs[0])
    print(row['name'],'program digest',g==row['graph_sha_sorted'],'file digest',bool(hit))
