from library import *
import hashlib,sys,json
sys.setrecursionlimit(18000)
rows=[json.loads(x) for p in sorted(D.glob('PREDICTIONS-*.jsonl')) for x in p.read_text().splitlines()]
doc=json.loads((D/'PROGRAM.json').read_bytes());seen=set();controls=[]
for r in rows:
    op=r['op']
    if op in seen:continue
    seen.add(op);m=Meter(doc);m.run(op,unpack(r['payload']));assert (m.W,m.C)==(r['W'],r['C'])
    for axis,idx in [('W',0),('C',1)]:
        grant=[m.W,m.C]
        if grant[idx]==0:continue
        grant[idx]-=1;rem=grant.copy();paid=[0,0];n=0
        for _,w,c in m.trace:
            if w>rem[0] or c>rem[1]:break
            rem[0]-=w;rem[1]-=c;paid[0]+=w;paid[1]+=c;n+=1
        else:raise AssertionError('no stop')
        key='cut-'+op+'-'+axis;b=encode(make_start(doc,op,unpack(r['payload']),*grant,key))
        controls.append(dict(key=key,cohort='control',op=op,payload=r['payload'],grant=grant,paid=paid,E=n,outcome={'W':'work','C':'construction'}[axis],sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
    controls.append(dict(r,cohort='linked-control',observer='linked-exact',paid=[r['W'],r['C']],outcome='return',linked=[[1,0],[r['W']-1,r['C']]]))
(D/'CONTROL-PREDICTIONS.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in controls))
print('control purchases',len(controls))
