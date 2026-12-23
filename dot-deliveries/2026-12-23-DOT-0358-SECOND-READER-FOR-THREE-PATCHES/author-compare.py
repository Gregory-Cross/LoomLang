import pathlib
p=pathlib.Path(__file__).parent
exec((p/'run-review.py').read_text().split('mode=sys.argv[1]')[0])
old=list(map(json.loads,open(next(pathlib.Path('inputs/dot-deliveries').glob('*0344*/results.jsonl')))))
docs=json.load(open(p/'documents.json'))[:30]
def render(v):
 if isinstance(v,int): return str(v)
 if v and v[0]=='case':return f'{v[1]}.{v[2]}({render(v[3])})'
 return '⟨'+','.join(render(x) for x in v)+'⟩'
with open(p/'author-compare-results.jsonl','w') as log:
 for a,d in zip(old,docs):
  b,raw,err=call(d,'repaired','ordinary')
  rs=list(map(json.loads,raw.splitlines()));ev=[x for x in rs if x.get('kind')=='private-event'];last=rs[-1];proj=last['projection']
  exp=a['value'] if isinstance(a.get('value'),int) else render(a['value']) if 'value' in a and a['outcome']=='return' else None
  if a['outcome']=='return':outcome=proj.get('result')==exp
  elif a['outcome'] in ('work','construction','live'):outcome=proj.get('stop',{}).get('axis')==a['outcome']
  else:
   phase=ev[-1].get('terminal',{}).get('stop',{}).get('scheduled_stage')
   outcome=proj.get('stop',{}).get('cause')=='test' and {'hold':'after_full_hold','commit':'after_commit','before-quote':None}[a['outcome']]==phase
  expected=[(x['values'],x['rooms'],x['growth']) for e in a['events'] for x in e.get('fragments',[]) if isinstance(x,dict) and x.get('phase')=='LiveCheck']
  got=[(x['values'],x['rooms'],x['growth']) for e in ev for x in e.get('fragments',[]) if isinstance(x,dict) and x.get('phase')=='LiveCheck']
  check={'outcome':outcome,'peak':last['largest_alive']==a['peak'],'paid':ev[-1]['committed_pair']==a['paid'],'livechecks':got==expected}
  log.write(json.dumps({'start':d['start'],'checks':check,'actual_paid':ev[-1]['committed_pair'],'model_paid':a['paid'],'actual_livechecks':got,'model_livechecks':expected})+'\n')
