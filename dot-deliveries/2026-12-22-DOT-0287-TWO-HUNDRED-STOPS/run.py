import json,hashlib,copy
from collections import Counter,defaultdict
from pathlib import Path
import model_a as A,model_b as B
P=Path('.').resolve()
U=P.parent/'inputs'
def compact(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def hashb(b):return hashlib.sha256(b).hexdigest()
def writej(name,obj): (P/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def chunks(stem,rows):
 index=[];part=1;lines=[];size=0
 for i,row in enumerate(rows):
  b=(json.dumps(row,ensure_ascii=False,separators=(',',':'),sort_keys=False) if stem=='DOCUMENTS' else compact(row)).encode()+b'\n';assert len(b)<250000
  if size+len(b)>240000:
   (P/f'{stem}-{part:02}.jsonl').write_bytes(b''.join(lines));part+=1;lines=[];size=0
  index.append({'index':i+1,'file':f'{stem}-{part:02}.jsonl','line':len(lines)+1,'sha256':hashb(b),'bytes':len(b)})
  lines.append(b);size+=len(b)
 if lines:(P/f'{stem}-{part:02}.jsonl').write_bytes(b''.join(lines))
 return index
manifest=json.loads((P/'INPUT_BINDINGS.json').read_text())
for f in manifest['files']:assert hashb((U/f['path']).read_bytes())==f['sha256']
docbytes=next(U.rglob('STARTS.jsonl')).read_bytes().splitlines(keepends=True)
source_index=json.loads(next(U.rglob('DOCUMENT-INDEX.json')).read_text())
assert len(docbytes)==len(source_index)==50
for i,(b,x) in enumerate(zip(docbytes,source_index),1):assert x['line']==i and x['bytes']==len(b) and x['sha256']==hashb(b)
original=[json.loads(b) for b in docbytes]
donors=list(range(1,16))+list(range(21,31))+[44]
phases=['before-quote','hold','commit']
def base(i,marker_id=None):
 d=copy.deepcopy(original[i-1]);d['grant']={'W':10000,'C':1000};d['context']['schedule']='no-external-interruption'
 d['selection']=[d['program']['entry'],'entry',1]
 if marker_id:
  d['batch']='DOT0287';d['start']=marker_id
 return d
full={};stat=Counter();pool=[];all_paid=0
for i in donors:
 d=base(i);a=A.Model(d).run();b=B.run(d,i)
 if a!=b:
  for j,(x,y) in enumerate(zip(a.get('events',[]),b.get('events',[]))):
   if x!=y:print('FIRST_DIFFERENCE',i,j,compact(x),compact(y));break
  print('ENDS',i,a['ending'],b['ending'],a['balances'],b['balances'])
  raise AssertionError('models')
 assert a['committed_prefix']<=500;all_paid+=len(a['events'])
 full[i]=a
 for j,e in enumerate(a['events']):
  stat[e['planned_row']]+=1
  for phase in phases:pool.append((i,j,phase))
print('DONORS',len(donors),'full_events',sum(stat.values()),'rows',len(stat),'full_balances_agree')
def evt(c):return full[c[0]]['events'][c[1]]
def row(c):return evt(c)['planned_row']
picks=[];picked=set();goals=[]
def choose(pred,label):
 for c in pool:
  if c not in picked and pred(c):
   picks.append(c);picked.add(c);goals.append(label);return c
 return None
open_context=lambda c:bool(evt(c)['context'])
required=sorted(stat)
for kind in required:
 for phase in phases:
  sel=lambda c:row(c)==kind and c[2]==phase
  n0=len(picks)
  for label,pred in [('first',lambda c:evt(c)['site'][2]==1),('later',lambda c:evt(c)['site'][2]>1),('open',open_context)]:
   choose(lambda c:sel(c) and pred(c),kind+'/'+phase+'/'+label)
  while len(picks)-n0<3:
   if not choose(sel,kind+'/'+phase+'/fill'):break
  assert len(picks)-n0>=3
def after_jump(c):
 i,j,z=c
 return j>0 and full[i]['events'][j-1]['jump_candidate'] and evt(c)['activation']!=full[i]['events'][j-1]['activation']
def lastarg(c):
 e=evt(c)
 if not e['context']:return False
 d,o,t,pos,a=e['context'][-1]
 if t!='argument':return False
 n=original[c[0]-1]['program']['definitions'][d]['sites'][o]
 return pos>=1 and n[0]=='call' and pos==len(n[2])-1
for phase in phases:
 for label,pred in [
 ('subject',lambda c:bool(evt(c)['subjects'])),
 ('jump-ready',lambda c:evt(c)['jump_candidate']),
 ('after-replacement',after_jump),
 ('last-arg',lastarg),
 ('first',lambda c:c[1]==0),
 ('last',lambda c:c[1]==len(full[c[0]]['events'])-1)]:
  # If any existing case already covers it, don't allocate again.
  if not any(c[2]==phase and pred(c) for c in picks):assert choose(lambda c:c[2]==phase and pred(c),label+'/'+phase)
assert len(picks)<=200
while len(picks)<200:
 for i in donors:
  if len(picks)==200:break
  c=choose(lambda c:c[0]==i and evt(c)['site'][2]>1,'cyclic-later')
  if not c:choose(lambda c:c[0]==i,'cyclic')
assert len(picks)==len(picked)==200
docs=[];answers=[];coverage=defaultdict(Counter);trace_rows=0;endings=Counter();extras=Counter()
def packet(d,i,label,kind,e0=None):
 global trace_rows
 a=A.Model(d).run();b=B.run(d,i);assert a==b,('scheduled difference',label)
 trace_rows+=len(a['events']);assert trace_rows+all_paid<=120000
 endings[a['ending']]+=1
 ans={k:v for k,v in a.items() if k!='events'};ans.update(name=d['start'],donor=f'S{i:02}',kind=kind,description=label,trace_rows=len(a['events']),trace_sha256=hashb((compact(a['events'])+'\n').encode()))
 if a['events']:ans['last_event']=a['events'][-1]
 docs.append(d);answers.append(ans)
 return a
for j,(i,ix,phase) in enumerate(picks,1):
 e=evt((i,ix,phase));d=base(i,f'M{j:03}');d['context']['schedule']={'selection':e['site'],'after':phase,'cause':'host-stop(memory)'}
 d['selection']=e['site'] if j%2==0 else (full[i]['events'][-1]['site'] if e['site']==[d['program']['entry'],'entry',1] else [d['program']['entry'],'entry',1])
 a=packet(d,i,goals[j-1],'scheduled',e);assert a['ending']=='interrupt'
 c=coverage[e['planned_row']+'/'+phase];c['count']+=1;c['first_visit']+=e['site'][2]==1;c['later_visit']+=e['site'][2]>1;c['open_context']+=bool(e['context'])
 c['pending_subject']+=bool(e['subjects'])
 for lab,pred in [('subject',bool(e['subjects'])),('jump-ready',e['jump_candidate']),('after-replacement',after_jump((i,ix,phase))),('last-arg',lastarg((i,ix,phase))),('first',ix==0),('last',ix==len(full[i]['events'])-1)]:
  if pred:extras[lab+'/'+phase]+=1
for k in range(20):
 i=k%5+1;d=base(i,f'N{k+1:02}')
 field=k//5
 marker=[['missing_definition','entry',1],['main','missing_occurrence',1],['main','a',1],['loop','done',99]][field]
 d['context']['schedule']={'selection':marker,'after':phases[k%3],'cause':'host-stop(memory)'}
 a=packet(d,i,['unknown-definition','unknown-occurrence','structural-target','legal-unreached'][field],'marker-control')
 assert a['ending']==('return' if field==3 else 'tool-error')
assert endings=={'interrupt':200,'tool-error':15,'return':5}
# Donor tapes independent of chosen marker; last event row includes actual earlier sample settlement.
tapes=[{'donor':f'S{i:02}','row':j+1,'event':e} for i in donors for j,e in enumerate(full[i]['events'])]
idx=chunks('DOCUMENTS',docs);ai=chunks('ANSWERS',answers);ti=chunks('TAPES',tapes)
for a,d in zip(ai,docs):a['name']=d['start']
for a,d in zip(idx,docs):a['name']=d['start']
(P/'INDEX.json').write_text(compact({'documents':idx,'answers':ai,'tapes':ti})+'\n')
writej('RESULTS.json',{'donors':len(donors),'donor_events':all_paid,'scheduled':200,'controls':20,'endings':dict(endings),'trace_rows':trace_rows,'coverage':{k:dict(v) for k,v in coverage.items()},'special_places':dict(extras),'paid_row_population':dict(stat),'missing_later_rows':[r for r in required if not any(row(c)==r and evt(c)['site'][2]>1 for c in pool)],'missing_open_rows':[r for r in required if not any(row(c)==r and open_context(c) for c in pool)],'two_methods_agree':True})
print('PASS',len(docs),'documents;',trace_rows,'scheduled/marker event rows;',all_paid,'full donor event rows; 21 inputs and 50 prior document-index hashes verified')
