"""usage: fresh.py REF.py-folder REF DELIVERY. The 17 fresh rows again: my own start bytes, the reference evaluator, both observers for the small ones."""
import json,sys,hashlib
sys.path.insert(0,sys.argv[1]);import ref
from interp import *;from start import start
b=sys.argv[3];p=json.load(open(b+'/PROGRAM-E3.json'));T={a['id']:a for a in map(json.loads,open(b+'/TESTS.jsonl'))}
def go(x,name,prog=p,obs='ordinary',grant=10**7):
    doc=start(x,name,3,prog,grant);c,o,e=ref.run(sys.argv[2],doc,obs)
    w=[0,0];n=0;res=None;run=None
    for l in o.splitlines():
        r=json.loads(l)
        if r['kind']=='private-event': w=[w[0]+r['event_debit'][0],w[1]+r['event_debit'][1]];n=r['committed_prefix_after'];run=r['committed_pair']
        elif r['kind']=='public-projection': res=r['projection'].get('result') or json.dumps(r['projection'])
    if c or not o: res=f'exit {c}: '+(e or '').strip()[:160]
    assert run is None or run==w,(run,w)
    return res,w,n,doc,o
if __name__=='__main__':
    ok=0;print('id | answer | W C events | paid sum = running pair | input bytes = author | output bytes = author | my walk agrees')
    for a in map(json.loads,open(b+'/ACTUAL.jsonl')):
        x=val(T[a['id']]['input']);res,w,n,doc,o=go(x,a['id'])
        v=priced(p,x);mine=(f'{v[0].ch}.{v[0].t}(⟨⟩)',[v[1],v[2]],v[3])
        s=[res==a['result'] and w==a['paid'] and n==a['events'],hashlib.sha256(doc).hexdigest()==a['input_sha256'],hashlib.sha256(o).hexdigest()==a['stdout_sha256'],mine==(res,w,n)]
        ok+=all(s);print(a['id'],'|',res,'|',*w,n,'|',*s)
    print('all four agree:',ok,'of 17')
