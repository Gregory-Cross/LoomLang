"""No checker import. Deterministic isolated synthetic wrong-output transformations."""
from pathlib import Path
import json,base64,hashlib,copy
Q=Path(__file__).resolve().parents[1];W=Q/'work';D=Q/'delivery'
enc=lambda x:(json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n').encode()
S=lambda b:hashlib.sha256(b).hexdigest()
b64=lambda b:base64.b64encode(b).decode()
decode=lambda b:base64.b64decode(b,validate=True)
ps=sorted([json.loads(x) for n in ('positive.jsonl','positive-analysis.jsonl') for x in (W/n).read_bytes().splitlines()],key=lambda x:x['id'])
recs={x['id']:list(map(json.loads,decode(x['record_b64']).split(b'\n')[:-1])) for x in ps}
def request(p,raw=None,question='record'):
 return {'doc_b64':p['doc_b64'],'record_b64':b64(raw) if raw is not None else p['record_b64'],'observer':p['observer'],'question':question}
def shape(p):
 rs=recs[p['id']];return '; '.join([p['source'],p['id'],','.join(dict.fromkeys(r.get('event',r.get('transition',r['kind'])) for r in rs)),('ending:'+str(next((k for k in ('result','stop','failure') if k in rs[-1].get('projection',{})),'pre-entry')))])
bank=[];index=[];seen=set()
def push(id,label,p,q,rule,delta):
 raw=enc(q);digest=S(raw);assert digest not in seen,(id,'duplicate request');seen.add(digest)
 bank.append({'id':id,'request':q})
 index.append({'id':id,'expected':label,'request_sha256':digest,'source':p['id'],'rule':rule,'delta':delta})
for p in ps:push('P-'+p['id'],'right',p,request(p),'actual old complete stream translated; card1',shape(p))
for i,p in enumerate(ps[:18]):
 push(f'U-{i+1:03}','unknown',p,request(p,question=('Did the actual machine execute this exact trace?' if i%2==0 else 'Did the programmer intend this result?')),'E3-e L121, external identity/receipt binding; evidence does not establish causal origin','unchanged right record, different external question')
families=[
 ('debit', 'E3-b L53–59; Commit publishes payment; E3-f L155 refusal pays prefix'),
 ('balance','E3-b L55; E3-e L131 committed_pair sums actual debits'),
 ('price','E3-b L23–51 exact tariff; E3-e L131 Quote/requested'),
 ('visit','E3 L3 run-wide site readiness visit count'),
 ('name','card0336 cl.1; E3-c revised sequential formation policy'),
 ('value','E3-e L121 exact rendered result; projection accesses'),
 ('order','E3-b L29 written order; E3 L3 commit order'),
 ('missing','E3-e L121, L139 complete private events and no missing line'),
 ('doubled','E3 L3 Commit order; E3-e L139 exactly required records'),
 ('ending','E3-e L121 preserve cut axis or interruption cause'),
 ('other','E3 L3 purchase fixes start+observer; E3-e L121 exact offer identity'),
 ('cutoff','E3-d L115 final LF; E3-e L139 incomplete strict prefix not complete')
]
def change(p,fam):
 rs=copy.deepcopy(recs[p['id']]);ev=[i for i,r in enumerate(rs) if r['kind']=='private-event']
 if fam=='other':
  other=next(x for x in ps if x['observer']==p['observer'] and (json.loads(decode(x['doc_b64']))['start']!=json.loads(decode(p['doc_b64']))['start']))
  return decode(other['record_b64']),'replace whole capture with different start '+other['id']
 if fam=='cutoff':return decode(p['record_b64'])[:-1],'remove final LF'
 if fam in ('order','missing','doubled'):
  if len(ev)<2:return
  i,j=ev[:2]
  if fam=='order':rs[i],rs[j]=rs[j],rs[i];delta=f'swap lines {i+1},{j+1}'
  elif fam=='missing':del rs[j];delta=f'delete priced line {j+1}'
  else:rs.insert(j,copy.deepcopy(rs[j]));delta=f'duplicate priced line {j+1}'
 elif fam=='value':
  x=rs[-1].get('projection',{})
  if 'result' not in x or not rs[-1]['private_projection_accesses']:return
  old=x['result'];x['result']=old+1 if type(old)==int else old+'!'
  delta=f'line {len(rs)} projection.result {old!r}→{x["result"]!r}'
 elif fam=='ending':
  x=rs[-1].get('projection',{}).get('stop')
  if x is None:return
  k='axis' if 'axis' in x else 'cause';old=x[k];x[k]=('construction' if old=='work' else 'work') if k=='axis' else 'different-cause';delta=f'line {len(rs)} projection.stop.{k} {old!r}→{x[k]!r}'
 else:
  for i in ev:
   r=rs[i]
   if fam=='debit':
    if 'commit' not in r['terminal']:continue
    old=r['event_debit'][0];r['event_debit'][0]+=1;delta=f'line {i+1} event_debit[0] {old}→{old+1}';break
   if fam=='balance':
    old=r['balances_before'][0];r['balances_before'][0]+=1;delta=f'line {i+1} balances_before[0] {old}→{old+1}';break
   if fam=='price' and r['requested'] is not None:
    old=r['requested'][0];r['requested'][0]+=1;delta=f'line {i+1} requested[0] {old}→{old+1}';break
   if fam=='visit':
    old=r['visit'];r['visit']+=1;delta=f'line {i+1} visit {old}→{old+1}';break
   if fam=='name':
    s=next((x for x in r['fragments'] if x['phase']=='Stage'),{})
    ref=s.get('reference')
    if not (type(ref)==list and len(ref)==2 and ref[0]=='formed' and ('natural' in s or 'header' in s or s.get('route')=='tuple')):continue
    z=r['fragments'].index(s);old=ref[1];s['reference']=['formed',old+1];delta=f'line {i+1} fragments[{z}].reference {old}→{old+1}';break
  else:return
 raw=b''.join(enc(r) for r in rs)
 assert raw!=decode(p['record_b64']);return raw,delta
for fam,rule in families:
 i=0
 for p in ps:
  outcome=change(p,fam)
  if not outcome:continue
  raw,delta=outcome
  q=request(p,raw)
  if S(enc(q)) in seen:continue
  i+=1;push(f'X-{fam}-{i:03}','wrong',p,q,rule,delta)
  if i==40:break
 print(fam,i)
(W/'requests.jsonl').write_bytes(b''.join(enc(x) for x in bank));(W/'index.jsonl').write_bytes(b''.join(enc(x) for x in index))
print('counts', {k:sum(x['expected']==k for x in index) for k in ('right','wrong','unknown')})
