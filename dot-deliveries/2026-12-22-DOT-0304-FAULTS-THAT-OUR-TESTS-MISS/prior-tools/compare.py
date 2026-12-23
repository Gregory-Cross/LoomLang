import json,pathlib,collections
p=pathlib.Path(__file__).resolve().parent
idx=json.loads((p/'index.json').read_bytes()); obs={(x['id'],x['observer']):x for x in map(json.loads,(p/'baseline.jsonl').open())}
assert len(obs)==2630
def render(v,root=True):
 if type(v)==int:return v if root else str(v)
 assert type(v)==list and v
 if v[0]=='t':return '⟨'+','.join(render(x,False) for x in v[1:])+'⟩'
 if v[0]=='c' and len(v)==4:return f'{v[1]}.{v[2]}({render(v[3],False)})'
 raise ValueError(v)
res=[]
for e in idx:
 a=e['answer']
 for observer in ('ordinary','linked-exact'):
  r=obs[e['id'],observer]; x=r['observation'];want={}
  if e['bank']==281:
   end=a['end'];want['outcome']='tool-error' if end=='B14' else end;want['result']=render(a['result']) if end=='return' else None
   want['paid']=a['paid']; want['paid_events']=sum(v['outcome']=='paid' for v in a['events'])
   if observer=='linked-exact' and end!='B14':
    # All source selections target main.entry's first accepted event.
    # First event's paid debit and immediate residual grants, not final balance.
    start=json.loads((p/'starts'/(e['id']+'.json')).read_bytes())
    assert start['selection']==['main','entry',1]
    first=a['events'][0];want['linked']=[first['request'],first['after']] if first['outcome']=='paid' else [None,None]
  else:
   v=a['ordinary']; end='return' if 'result' in v else 'failure' if 'failure' in v else v['stop']['axis']
   want['outcome']=end
   want['result']=v.get('result') if end=='return' else dict(held=v['failure']['held'],**v['failure']['payload']) if end=='failure' else None
   want['paid']=a['paid'];want['paid_events']=a['events_paid']
   if observer=='linked-exact':
    z=a['linked_exact'];want['linked']=[z['selected_debit'],z['available']] if 'selected_debit' in z else None
  diff={k:dict(expected=v,actual=x.get(k)) for k,v in want.items() if x.get(k)!=v}
  res.append(dict(id=e['id'],observer=observer,sha256=r['canonical_sha256'],expected=want,observed={k:x.get(k) for k in want},difference=diff))
with (p/'comparison.jsonl').open('w') as f:
 for r in res:print(json.dumps(r,ensure_ascii=False),file=f)
print(collections.Counter((r['id'][:4],r['observer'],bool(r['difference'])) for r in res))
print(collections.Counter(k for r in res for k in r['difference']))
print([r for r in res if r['difference']][:10])
