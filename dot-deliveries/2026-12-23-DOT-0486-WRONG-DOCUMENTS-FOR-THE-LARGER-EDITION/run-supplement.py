import pathlib,subprocess,json,hashlib,time,re
import panel,supplement
q=panel.q;preds=iter((q/'delivery/SUPPLEMENT-PRED.jsonl').read_text().splitlines());exe=q/'new-build/evaluator'
start=time.monotonic()
with (q/'delivery/SUPPLEMENT.jsonl').open('w') as f:
 for i,(id,o,b) in enumerate(supplement.gen()):
  p=json.loads(next(preds));assert p[:4]==[id,o,hashlib.sha256(b).hexdigest(),len(b)]
  if time.monotonic()-start>420:break
  if id.startswith('original-'):
   doc=json.loads(b);key=doc['batch']+'/'+doc['start']
  elif id.startswith('mutation-'):key='D486/M'+id.split('-')[1]
  else:key='D486/'+id
  t=time.monotonic()
  try:
   r=subprocess.run([str(exe),key,o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=8)
   lines=r.stdout.splitlines();last=json.loads(lines[-1]) if lines else {};kind=last.get('kind')
   obs=['reported',last.get('report',{}).get('cause')] if r.returncode==0 and kind=='pre-entry' else ['taken','projection'] if r.returncode==0 and kind=='public-projection' else ['refused','exit2'] if r.returncode==2 and not r.stdout else ['incomplete','other exit or prefix']
   err=r.stderr.decode('utf8','replace')
   # classify known text categories without publishing diagnostics
   errorclass='walk' if 'walk' in err else 'grounds' if 'ground' in err else 'reader' if 'reader' in err or 'document' in err else 'other' if err else 'none'
   rec=dict(id=id,observer=o,doc_sha=p[2],bytes=p[3],pred=p[4],observed=obs,exit=r.returncode,stdout_sha=hashlib.sha256(r.stdout).hexdigest(),stdout_bytes=len(r.stdout),stdout_lines=len(lines),stderr_sha=hashlib.sha256(r.stderr).hexdigest(),stderr_class=errorclass,seconds=round(time.monotonic()-t,6))
  except subprocess.TimeoutExpired:rec=dict(id=id,observer=o,doc_sha=p[2],pred=p[4],observed=['incomplete','timeout'],seconds=round(time.monotonic()-t,6))
  # exact ground for report; no error text matching
  rec['equal']=rec['observed'][0]==p[4][0] and (p[4][0]!='reported' or rec['observed'][1]==p[4][1])
  f.write(json.dumps(rec,separators=(',',':'))+'\n');f.flush()
 print(i+1,time.monotonic()-start)
