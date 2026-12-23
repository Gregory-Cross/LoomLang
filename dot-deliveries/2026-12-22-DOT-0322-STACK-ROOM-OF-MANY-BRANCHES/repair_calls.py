from pathlib import Path as P
import sys,hashlib,json
from generate import CALLS,flat,enc,layout,estimate
out=P(sys.argv[1]);out.mkdir(exist_ok=True);rows=[]
for n in CALLS:
    docs=[];first=None
    for j in sorted({0,n//2,n-1}):
        d=flat(n,j,True);ident=f'calls-r1-{n}'
        d['start']=f'{ident}-take{j}';d['context']['program']=ident
        h=d['program']['definitions']['h'];h['sites']={'r':['prim','add',['lx','ly']],'lx':['local','h.x'],'ly':['local','h.y']}
        b=enc(d);fn=d['start']+'.json';(out/fn).write_bytes(b)
        docs.append(dict(path=fn,sha256=hashlib.sha256(b).hexdigest(),branch=j));first=first or d
    row=dict(family='calls-r1',size=n,design=ident,docs=docs,models={})
    for new,label in ((False,'old'),(True,'new')):
        model={}
        for i,(name,de) in enumerate(first['program']['definitions'].items()):
            c=layout(de,new);model[name]=dict(cells=c[0],binders=c[1],temps=c[2],approx_frame=estimate(de,c,new,i==0))
        row['models'][label]=model
    rows.append(row)
(out/'PREDICTIONS.json').write_text(json.dumps(rows,indent=2)+'\n')
print(len(rows),'separately frozen corrected designs')
