"""Serial linked-exact capture and independent comparison to frozen arithmetic."""
import argparse,hashlib,json,pathlib,resource,subprocess,tempfile,time
p=argparse.ArgumentParser();p.add_argument('exe',type=pathlib.Path);p.add_argument('packet',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);a=p.parse_args()
exe=a.exe.resolve();root=a.packet.resolve();out=a.out.resolve();out.mkdir()
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
cap=8_000_001
def lim():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(cap,cap))
allplans=json.loads((root/'PRICE-FREEZE.json').read_text())+json.loads((root/'READER-FREEZE.json').read_text())
for e in allplans:
 b=(root/'starts'/(e['name']+'.json')).read_bytes();j=json.loads(b);key=j['batch']+'/'+j['start']
 t=time.monotonic(); fault=None
 with tempfile.TemporaryFile() as stdout,tempfile.TemporaryFile() as stderr:
  try: status=subprocess.run([str(exe),key,'linked-exact','program-stdin',str(len(b))],input=b,stdout=stdout,stderr=stderr,preexec_fn=lim,timeout=12).returncode
  except subprocess.TimeoutExpired: status=None;fault='timeout'
  stdout.seek(0);body=stdout.read(cap);stderr.seek(0);diag=stderr.read(cap)
 if len(body)>=cap or len(diag)>=cap:fault='byte cap'
 if status is not None and status<0:fault='signal '+str(-status)
 (out/(e['name']+'.jsonl')).write_bytes(body);(out/(e['name']+'.stderr')).write_bytes(diag)
 actual={'exit':status,'incomplete':fault,'sha256':hashlib.sha256(body).hexdigest(),'input_sha256':hashlib.sha256(b).hexdigest(),'record_bytes':len(body),'stderr':diag.decode(errors='replace'),'wall_s':round(time.monotonic()-t,6)}
 try:
  rows=[json.loads(v) for v in body.splitlines()]; private=[v for v in rows if v.get('kind')=='private-event']; pub=[v['projection'] for v in rows if v.get('kind')=='public-projection']
  actual['events']=[{'site':r['site'],'request':r.get('requested'),'debit':r['event_debit'],'paid':r['committed_pair']} for r in private]
  actual['total']=[sum(r['event_debit'][i] for r in private) for i in (0,1)]
  if pub:
   assert len(pub)==1
   v=pub[0];actual.update(result=v.get('result'),selected=v.get('selected_debit'),available=v.get('available'))
   actual['end']='return' if 'result'in v else ({'W':'work','C':'construction','work':'work','construction':'construction'}.get(v.get('stop',{}).get('axis')) or 'other')
  else:actual['end']='document-error' if status==2 and not rows else 'other'
 except (ValueError,TypeError,KeyError,AssertionError) as exc:actual['parse_error']=str(exc)
 expected_exit=e.get('expect_exit',0);expected_end=e.get('expected_end','return'); wrong=[]
 if status!=expected_exit or fault:wrong.append('exit/cap')
 if 'parse_error'in actual or actual.get('end')!=expected_end:wrong.append('end/parse')
 if expected_exit==0:
  if diag:wrong.append('diagnostic')
  for key in ['total','selected','available','result']:
   if actual.get(key)!=e[key]:wrong.append(key)
 elif body:wrong.append('unexpected records')
 print(json.dumps({'name':e['name'],'row':e['row'],'expected':e,'actual':actual,'disagreements':wrong},ensure_ascii=False),flush=True)
