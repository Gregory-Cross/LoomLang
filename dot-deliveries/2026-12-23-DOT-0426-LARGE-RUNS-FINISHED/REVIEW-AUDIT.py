import json,hashlib,collections
from pathlib import Path
import sys
p=Path(sys.argv[1])
raw=p.read_bytes()
rows=[json.loads(l) for l in raw.splitlines()]
assert len(rows)==100 and raw.endswith(b'\n')
print('sha256',hashlib.sha256(raw).hexdigest())
print('kinds',dict(collections.Counter(r['kind'] for r in rows)))
e=[r for r in rows if r['kind']=='private-event']
print('events',dict(collections.Counter(r['event'] for r in e)))
print('structure',dict(collections.Counter(r['transition'] for r in rows if r['kind']=='private-structure')))
ctx=e[0]['start_context'];ident=(e[0]['batch'],e[0]['start'],e[0]['observer'])
left=e[0]['balances_before'][:];initial=e[0]['initial'];ordinal=e[0]['committed_prefix_before']; start_ord=ordinal
assert all(r['batch']==ident[0] and r['start']==ident[1] and r['observer']==ident[2] for r in rows)
assert all(r['start_context']==ctx for r in rows[:-1])
assert initial==[ctx['grant']['W'],ctx['grant']['C']]
ap=[0,0]
for row in rows[:-1]:
    if row['kind']=='private-structure':
        assert row['available']==left and row['committed_prefix']==ordinal
        continue
    assert row['initial']==initial and row['balances_before']==left and row['committed_prefix_before']==ordinal
    d=row['event_debit']; assert len(d)==2 and d[0]>0 and d[1]>=0
    assert row['requested']==d and row['attempted_debit']==d and row['latest_debit']==d and row['debit_attempted']==True and row['deficits']==[0,0]
    assert row['phase']=='Commit' and set(row['terminal'])=={'commit'}
    c=row['terminal']['commit']; fs=[f for f in row['fragments'] if f['phase']=='Commit']
    assert len(fs)==1 and fs[0]['paid_event']==c and fs[0]['debit']==d
    ordinal+=1
    assert c['commit_ordinal']==row['committed_prefix_after']==ordinal
    assert all(c[k]==row[k] for k in ('activation','definition','occurrence','site','visit'))
    left=[q-v for q,v in zip(left,d)]
    assert min(left)>=0 and row['settled']==left and row['committed_pair']==[q-v for q,v in zip(initial,left)]
    assert row['outstanding']==[0,0] and row['held_account']==[] and row['holds_released']==[]
    assert sum(x[0] for x in row['holds_consumed'])==d[0] and sum(x[1] for x in row['holds_consumed'])==d[1]
    ap=[q+v for q,v in zip(ap,d)]
print('identity',ident)
print('local paid ordinals',start_ord+1,ordinal,'contiguous',ordinal-start_ord)
print('first before',e[0]['balances_before'],'last settled',left,'tail debit',ap)
print('previous reported debit [initial minus first before]',[q-v for q,v in zip(initial,e[0]['balances_before'])])
print('global reported grant',initial,'global reported debit',e[-1]['committed_pair'])
print('last public',rows[-1]['projection'],'access',rows[-1]['private_projection_accesses'])
for i,r in enumerate(rows[-6:-1],start=95):
 print('tail row',i,'kind',r['kind'],'site',r.get('site'),'event',r.get('event',r.get('transition')),'prefix',r.get('committed_prefix_after',r.get('committed_prefix')),'settled',r.get('settled',r.get('available')),'source',r.get('source'),'fragment publications',[f.get('publication') for f in r.get('fragments',[]) if f.get('phase')=='Commit'])
print('PASS local ledger only')
