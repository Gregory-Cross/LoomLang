import json,pathlib,sys,collections,csv,hashlib,lzma,base64,struct
D=pathlib.Path(__file__).parent; W=pathlib.Path(sys.argv[1])
items={}
for p in [*D.glob('STARTS-*.json'),*D.glob('SUPPLEMENT-*.json'),*D.glob('STRUCTURE-*.json'),*D.glob('MODE-*.json'),*D.glob('GUARD-*.json')]:
 for row in json.loads(p.read_text()):items[row['id']]=row
allrows=[]
for batch,file,raw in [('first','runs.jsonl','raw'),('supplement','supp.jsonl','raw-supp'),('structure','structure.jsonl','raw-structure'),('mode','mode.jsonl','raw-mode'),('guard','guard.jsonl','raw-guard'),('guard-literal','guard-literal.jsonl','raw-guard-literal')]:
 for run in map(json.loads,(W/file).open()):
  id=run['id'];ob=run['observer'];doc=items.get(id,{})
  out=(W/raw/(id+'--'+ob+'.out')).read_bytes();err=(W/raw/(id+'--'+ob+'.err')).read_bytes()
  assert hashlib.sha256(out).hexdigest()==run['stdout_sha256'];assert hashlib.sha256(err).hexdigest()==run['stderr_sha256']
  x=[json.loads(l) for l in out.split(b'\n') if l]
  proj=next((r.get('projection',r.get('fields')) for r in reversed(x) if r.get('kind') in ('public-projection','projection')),None) or {}
  event=[r for r in x if r.get('kind')=='private-event']
  total=event[-1].get('committed_pair') if event else None
  opdebits=[(r.get('event'),r.get('event_debit')) for r in event]
  result=proj.get('result',proj.get('return'))
  actual='tool' if run['exit']==2 else 'CAP/FAIL' if run['status']!='run' else 'refusal' if any(r.get('kind') in ('pre-entry','pre-entry-refusal') for r in x) else 'return' if result is not None else 'stop' if 'stop' in proj else 'boundary' if any(r.get('kind')=='unpriced-boundary' for r in x) else 'OTHER'
  exp=run['expected']; exp='return' if exp=='observer-split' and ob=='ordinary' else 'refusal' if exp=='observer-split' else exp
  expected_result=doc.get('value')
  if id.startswith('graph-'):expected_result={'local':'2','literal':'1','add':'3','sub':'1'}[id.rsplit('-',1)[1]] if exp=='return' else None
  expected_debit=doc.get('debit')
  match=actual==exp and (actual!='return' or expected_result is None or str(result)==expected_result) and (actual!='return' or expected_debit is None or expected_debit==total)
  reason=run['stderr'].strip()
  if actual=='refusal':reason=str(next((r.get('report',r.get('reason')) for r in x if r.get('kind') in ('pre-entry','pre-entry-refusal')),''))
  allrows.append({'batch':batch,'id':id,'observer':ob,'expect':exp,'actual':actual,'expected_result':expected_result,'actual_result':result,'expected_debit':expected_debit,'actual_debit':total,'event_debits':opdebits,'sample':proj.get('selected_debit'), 'reason':reason,'match':match,'exit':run['exit'],'seconds':run['seconds'],'stdout_sha256':run['stdout_sha256'],'stderr_sha256':run['stderr_sha256'],'compiler':'NOT RUN (missing current source bindings)'})
# TSV full row classification; JSON for structured lists.
keys=list(allrows[0])
for i in range(0,len(allrows),100):
 with (D/f'RUNS-{i//100:02}.tsv').open('w') as f:
  w=csv.DictWriter(f,keys,delimiter='\t');w.writeheader()
  for r in allrows[i:i+100]:w.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for k,v in r.items()})
summary={'n':len(allrows),'classes':dict(collections.Counter(r['actual'] for r in allrows)),'by_batch':{b:{'count':sum(r['batch']==b for r in allrows),'matches':sum(r['batch']==b and r['match'] for r in allrows),'mismatches':sum(r['batch']==b and not r['match'] for r in allrows)} for b in ('first','supplement','structure','mode','guard','guard-literal')},'total_child_seconds':sum(r['seconds'] for r in allrows)}
(D/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
print(summary)
# Reproduce raw outputs and errors exactly as LF-delimited metadata then byte lengths.
blob=bytearray()
for r in allrows:
 raw={'first':'raw','supplement':'raw-supp','structure':'raw-structure','mode':'raw-mode','guard':'raw-guard','guard-literal':'raw-guard-literal'}[r['batch']];id=r['id'];ob=r['observer']
 out=(W/raw/(id+'--'+ob+'.out')).read_bytes();err=(W/raw/(id+'--'+ob+'.err')).read_bytes()
 header=json.dumps({k:r[k] for k in ('batch','id','observer','exit','stdout_sha256','stderr_sha256')},separators=(',',':')).encode()
 blob+=struct.pack('>III',len(header),len(out),len(err))+header+out+err
z=base64.b64encode(lzma.compress(blob,preset=6))
for i in range(0,len(z),96000):(D/f'RAW-{i//96000:03}.xz.b64').write_bytes(z[i:i+96000])
(D/'RAW-MANIFEST.json').write_text(json.dumps({'records':len(allrows),'bytes':len(blob),'sha256':hashlib.sha256(blob).hexdigest(),'base64_bytes':len(z),'chunks':(len(z)+95999)//96000},indent=2)+'\n')
