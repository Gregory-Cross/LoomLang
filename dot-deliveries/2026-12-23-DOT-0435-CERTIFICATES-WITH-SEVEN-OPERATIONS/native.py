import json,hashlib,pathlib,subprocess,time,sys,resource,tempfile
D=pathlib.Path(__file__).resolve().parent
exe=pathlib.Path(sys.argv[1]).resolve();assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
expected={(x['name'],x['profile']):x for x in map(json.loads,(D/'RESULTS.jsonl').open())}
for name in ('matrix2','matrix2-wrong','poly31'):
 p=D/'starts'/(name+'-a3b-pair.json');raw=p.read_bytes();doc=json.loads(raw);want=expected[(name,'a3b-pair')]
 assert hashlib.sha256(raw).hexdigest()==want['start_sha256']
 t=time.monotonic();h=hashlib.sha256();nb=lines=0;result=None;W=C=E=0;pre=None;err=False;nonjson=0
 with tempfile.TemporaryFile()as e:
  proc=subprocess.Popen(['timeout','40',str(exe),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=e)
  proc.stdin.write(raw);proc.stdin.close()
  for line in proc.stdout:
   h.update(line);nb+=len(line);lines+=1
   try:r=json.loads(line)
   except ValueError:nonjson+=1;continue
   if r.get('kind')=='private-event':W,C=r.get('committed_pair',[W,C]);E=r.get('committed_prefix_after',E)
   if r.get('kind')=='pre-entry':pre=r.get('report')
   if r.get('kind')=='public-projection':result=r.get('projection',{}).get('result')
  rc=proc.wait();e.seek(0);err=e.read()
 row=dict(name=name,exit=rc,result=result,W=W,C=C,E=E,bytes=nb,lines=lines,record_sha256=h.hexdigest(),seconds=round(time.monotonic()-t,6),stderr_sha256=hashlib.sha256(err).hexdigest(),stderr_bytes=len(err),stderr_head=err[:160].decode('utf8','backslashreplace'),pre=pre,nonjson=nonjson,match=(rc==0 and not err and not nonjson and (result,W,C,E)==(want['result'],want['W'],want['C'],want['events'])))
 print(json.dumps(row,ensure_ascii=False),flush=True)
