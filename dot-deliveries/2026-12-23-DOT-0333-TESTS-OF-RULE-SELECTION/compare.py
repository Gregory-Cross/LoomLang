"""Compare captured actual record to pre-frozen semantic forecast, wire projection only.
Access/binding tuple normalization maps actual REF spellings; no forecast changes.
"""
from pathlib import Path
import json,sys,hashlib,collections,copy
Q=Path(sys.argv[1]);W=Q/'work';P=W/'panel';RAW=W/'raw';SHA=lambda b:hashlib.sha256(b).hexdigest();expected={x['id']:x['expected'] for x in map(json.loads,(P/'EXPECTED.jsonl').open())};stats=list(map(json.loads,(W/'raw-index.jsonl').open()));assert len(stats)==290

def diffs(a,b,p=''):
 if type(a)!=type(b):return [(p,a,b)]
 if type(a)==dict:
  return [r for k in sorted(a.keys()|b.keys()) for r in ([(p+'/'+k,a.get(k),b.get(k))] if k not in a or k not in b else diffs(a[k],b[k],p+'/'+k))]
 if type(a)==list:
  if len(a)!=len(b):return [(p+'/length',len(a),len(b))]
  return [z for i,(x,y) in enumerate(zip(a,b)) for z in diffs(x,y,p+'/'+str(i))]
 return [] if a==b else [(p,a,b)]

def access(a):
 k=a['access'];return ['slot' if k=='pattern-payload-reference' else 'header' if k in ('pattern-header','empty-payload-header') else k,a['parameter_position'],a['payload_depth'],a.get('obtained_reference') if k=='pattern-payload-reference' else a['reference']]
def bindings(items):return [[x['binder'],x['reference'],x['parameter_position'],x['payload_depth']] for x in items]
def rule(x):
 q={'site':x['site'],'visit':x['visit'],'activation':x['activation'],'target':x['target'],'prefix':x['committed_prefix'],'available':x['available'],'ready':[a['reference'] for a in x['ready_arguments']],'ready_paid':[a['paid_event'] for a in x['ready_arguments']],'selection':x['selection'],'phase':x['phase']}
 if x['selection']=='unreached':return q
 q.update(callee_activation=x['callee_activation'],call_commit_ordinal=x['call_commit_ordinal'],rejected=[])
 for y in x['rejected']:
  f=y['failure'];z={'position':y['failing_position'],'depth':f['payload_depth'],'reason':f['reason']}
  for k in ('expected','observed'):
   if k in f:z[k]=f[k]
  q['rejected'].append({'rule':y['rule'],'failure':z,'accesses':list(map(access,y['accesses'])),'discarded':bindings(y['discarded_bindings'])})
 if x['selection']=='matched':
  y=x['selected'];q['selected']={'rule':y['rule'],'body':y['body']['occurrence'],'accesses':list(map(access,y['accesses'])),'substitution':bindings(y['substitution'])}
 else:q['failure']=x['failure']
 return q

def event(x):
 term=x['terminal'];stop=term.get('stop');comm='commit' in term;after=(stop.get('after',stop.get('axis')) if stop else None);status='commit-stop' if comm and stop else 'commit' if comm else 'stop' if 'cause' in stop else 'cut'
 return {'site':x['site'],'place':[x['definition'],x['occurrence'],x['visit']],'activation':x['activation'],'event':x['event'],'visit':x['visit'],'before':x['balances_before'],'request':x['requested'],'debit':x['event_debit'],'paid':x['committed_pair'],'settled':x['settled'],'prefix':x['committed_prefix_after'],'terminal':status,'phase':x['phase'],'after':after}

def parse(index):
 id=index['id'];o=index['observer'];raw=(RAW/(id+'-'+o+'.jsonl')).read_bytes();assert SHA(raw)==index['stdout_sha'];doc=json.load((P/(id+'.json')).open());e=expected[id];extra=[]
 def check(condition,why):
  if not condition:extra.append(why)
 if index['incomplete']:return {'incomplete':index['incomplete']},extra,None
 if index['exit']!=0:
  return {'exit':index['exit'],'ending':'document-error' if index['exit']==2 and not raw else 'tool-error','events':[],'rules':[],'structures':[],'timeline':[],'paid':[0,0],'linked':None},extra,None
 assert raw and raw.endswith(b'\n');rr=[json.loads(x) for x in raw[:-1].split(b'\n')]
 if rr[-1]['kind']=='pre-entry':
  r=rr[-1]['report'];check(len(rr)==1,'preentry singleton')
  expected_extras={'R21':{'category':'admission','locus':{'kind':'rule-head','definition':'f','rule':0},'expected':1,'observed':2},'R22':{'category':'admission','locus':{'kind':'rule-head','definition':'f','rule':1,'parameter_position':1,'payload_depth':0},'choice':'a','alternative':2,'count':2},'R26':{'category':'profile','locus':{'kind':'definition','definition':'f'},'operation':'rule-selection','profile':'a3a-pair'}}[id[:3]]
  check(all(r.get(k)==v for k,v in expected_extras.items()) and r.get('detail')==r.get('cause') and r.get('phase')=='pre-entry' and r.get('subject')=={'kind':'program','program':'P'},'preentry extra members from page')
  return {'exit':0,'ending':'report','cause':r['cause'],'events':[],'rules':[],'structures':[],'timeline':[],'paid':[0,0],'linked':None},extra,None
 check(rr[-1]['kind']=='public-projection','terminal projection');events=[];rules=[];structures=[];timeline=[];laststop=None
 for x in rr[:-1]:
  if x['kind']=='private-event':
   ev=event(x);events.append(ev);timeline.append(['event',ev['site'],ev['visit']]);laststop=x['terminal'].get('stop') or laststop;frags=[f['phase'] for f in x['fragments']]
   if ev['terminal'] in ('commit','commit-stop'):
    check(frags.count('FullHold')==1 and frags.count('Commit')==1 and 'Hold' not in frags and not any('replaces' in f for f in x['fragments'] if f['phase']=='FullHold'),'paid exactly one full hold/commit '+ev['site']);check(x['debit_attempted'] and x['attempted_debit']==ev['request'],'paid attempt '+ev['site'])
   elif ev['terminal']=='cut':check(not x['debit_attempted'] and not x['holds_reached'] and not x['holds_released'] and 'Commit' not in frags,'unfunded attempt '+ev['site'])
   elif ev['after']=='before-quote':check(x['requested'] is None and x['attempted_debit'] is None and not x['debit_attempted'] and not frags and not x['holds_reached'] and not x['holds_released'] and x['terminal']['stop']['outstanding_at_stop']==[0,0],'before quote boundary '+ev['site'])
   elif ev['after']=='hold':check(frags[-2:]==['HostStop','Release'] and frags.count('FullHold')==1 and not ('Stage' in frags or 'Commit' in frags) and x['terminal']['stop']['outstanding_at_stop']==ev['request'] and x['holds_released']==[ev['request']],'held stop release '+ev['site'])
   if ev['terminal']=='commit-stop':check(x['terminal']['stop']['outstanding_at_stop']==[0,0],'commit stop no outstanding')
  elif x.get('transition')=='rule-selection':
   z=rule(x);rules.append(z);timeline.append(['rule-selection',z['site'],z['visit']]);check([a['position'] for a in x['ready_arguments']]==list(range(1,len(x['ready_arguments'])+1)),'ready argument order')
   # Bare-none ready origin also applies at a refused quote, not only at a selected head.
   for a in x['ready_arguments']:
    if a['reference']==['builtin','none'] and id.startswith('R23'):
     want={'activation':1,'definition':'main','occurrence':'x1','origin':'Q-CaseNone','site':'main.x1','visit':1};check(a.get('origin')==want,'bare none ready origin')
   if x['selection']=='unreached':check(not any(k in x for k in ('callee_activation','call_commit_ordinal','rejected','selected','failure')),'unreached omits matcher members');continue
   for y,key in [(k,'discarded_bindings') for k in x['rejected']]+([(x['selected'],'substitution')] if 'selected' in x else []):
    for b in y[key]:
     a=x['ready_arguments'][b['parameter_position']-1];check(b['activation']==z['callee_activation'] and b['rule']==y['rule'] and b['bound_at_prefix']==z['prefix'] and b['argument_reference']==a['reference'] and b['argument_paid_event']==a['paid_event'],'binding provenance at '+z['site']+' '+b['binder']);check(b.get('argument_origin')==a.get('origin'),'bare none binding origin')
  elif x.get('transition') in ('analysis-enter','analysis-select'):
   z={'transition':x['transition'],'site':x['site'],'visit':x['visit'],'prefix':x['committed_prefix']}
   if x['transition']=='analysis-select':z.update(selection=x['selection']['kind'],reference=x['selection'].get('reference'))
   structures.append(z);timeline.append([z['transition'],z['site'],z['visit']])
  else:extra.append('unexpected structure '+str(x.get('transition')))
 p=rr[-1]['projection'];aa=rr[-1]['private_projection_accesses'];check(p.get('later_readable_state')=={} and p.get('public_actions')==[],'projection other public members')
 if 'result' in p:
  end={'ending':'return','result':p['result'],'reference':aa[0]['reference']}
 elif 'failure' in p:
  f=p['failure'];args=f['payload']['arguments'];roots=[next(x['reference'] for x in aa if x.get('failure_argument')==j+1) for j in range(len(args))];end={'ending':'failure','definition':f['payload']['definition'],'arguments':args,'refs':roots,'held':f['held']}
 else:
  st=p['stop'];end={'ending':'cut','axis':st['axis']} if 'axis' in st else {'ending':'stop','cause':st['cause'],'after':laststop['after']};check(not aa,'stop projection no value reads')
 link=[p['selected_debit'],p['available']] if o=='linked-exact' else None;check((o=='ordinary')==('selected_debit' not in p and 'available' not in p),'observer sample presence')
 paid=[sum(a['debit'][i] for a in events) for i in range(2)];check(paid==events[-1]['paid'],'sum actual event debits')
 return {'exit':0,'events':events,'rules':rules,'structures':structures,'timeline':timeline,'end':end,'paid':paid,'available':events[-1]['settled'],'ordinary':end,'linked':link},extra,rr

def main():
 out=[];tot=collections.Counter()
 for row in stats:
  id=row['id'];ob=row['observer'];want=copy.deepcopy(expected[id]);actual,extra,_=parse(row)
  if ob=='ordinary':want['linked']=None
  d=diffs(want,actual);tot['match' if not d else 'difference']+=1;tot['wire_checks_ok' if not extra else 'wire_checks_diff']+=1;out.append({'id':id,'observer':ob,'model_match':not d,'differences':d,'extra_wire_checks':extra,'normalized':actual})
 (W/'comparisons.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in out));print(dict(tot));
 for x in out:
  if not x['model_match'] or x['extra_wire_checks']:print(x['id'],x['observer'],x['differences'][:4],x['extra_wire_checks'][:4])
if __name__=='__main__':main()
