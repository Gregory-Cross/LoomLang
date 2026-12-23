from pathlib import Path
import json,hashlib,base64,gzip
P=Path(__file__).parent
def read(r):
 b=gzip.decompress(b''.join(base64.b64decode((P/'captures'/p).read_bytes()) for p in r['record']['parts']));assert hashlib.sha256(b).hexdigest()==r['record']['sha256']
 return list(map(json.loads,b.splitlines()))
with open(P/'BOUNDARY-AUDIT.jsonl','w') as f:
 for r in map(json.loads,(P/'RESULTS.jsonl').read_text().splitlines()):
  if r['kind']!='host' and r['key'] not in ('ruled-call-stop','ruled-body-stop','waiting-failure','waiting-stop'):continue
  a=read(r);x=[t for t in a if t.get('kind')=='private-event'][-1];t=x['terminal'];ph=[y['phase'] for y in x['fragments']];checks={}
  sel=[(y.get('transition'),y.get('selection')) for y in a if y.get('kind')=='private-structure' and y.get('transition')=='rule-selection']
  if r['kind']=='host':
   s=t['stop'];after=s['after'];checks['stop_phase']=s['phase']=='HostStop';checks['zero_outstanding']=x['outstanding']==[0,0]
   if after=='before-quote':checks['before']=x['requested'] is None and x['event_debit']==[0,0] and not ph and 'commit'not in t and not x['debit_attempted'] and s['outstanding_at_stop']==[0,0]
   elif after=='hold':checks['hold']=ph[-2:]==['HostStop','Release'] and x['event_debit']==[0,0] and 'commit'not in t and s['outstanding_at_stop']==x['requested'] and x['fragments'][-1]['pair']==x['requested']
   else:checks['commit']='commit'in t and x['event_debit']==x['requested'] and s['outstanding_at_stop']==[0,0]
   if 'ruled' in r['key']:checks['no_matcher']=not sel
  elif r['key']=='ruled-call-stop':checks['unreached']=sel==[('rule-selection','unreached')]
  elif r['key']=='ruled-body-stop':checks['matched']=sel==[('rule-selection','matched')]
  elif r['key']=='waiting-failure':checks['unmatched']=sel==[('rule-selection','unmatched')] and not any(t.get('site')=='main.sum' for t in a)
  elif r['key']=='waiting-stop':checks['matched_wait']=sel==[('rule-selection','matched')] and not any(t.get('site')=='main.sum' for t in a)
  print(json.dumps({'key':r['key'],'observer':r['observer'],'phases':ph,'selection':sel,'checks':checks}),file=f)
