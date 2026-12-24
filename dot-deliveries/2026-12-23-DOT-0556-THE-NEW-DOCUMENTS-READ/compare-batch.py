import pathlib,hashlib,csv,json,sys,subprocess,fcntl,resource,collections,time
r=pathlib.Path(sys.argv[1]);ref=pathlib.Path(sys.argv[2]);w=r/'work';delivery=r/'delivery';old=564*2
mode=sys.argv[3] if len(sys.argv)>3 else 'final'
p=w/('final-added-starts.jsonl' if mode=='final' else 'added-starts.jsonl')
brows=p.read_bytes().split(b'\n')[:-1];rows=list(csv.DictReader((w/'added-set.tsv').open(),delimiter='\t'))
expected={(v['name'],v['observer']):v for v in csv.DictReader((w/'added-expected.tsv').open(),delimiter='\t')}
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
h=lambda b:hashlib.sha256(b).hexdigest()
counts=collections.Counter();t=time.monotonic()
with open(r.parent/'loom-workshop-r5/build.lock','w') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:q=subprocess.run(['node',str(delivery/'capture-model.mjs'),str(p),str(w/'added-set.tsv'),str(w/f'{mode}-model-raw.jsonl')],capture_output=True,timeout=120,preexec_fn=cap)
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
 assert q.returncode==0,(q.returncode,h(q.stderr))
print('model capture complete',flush=True)
model=[json.loads(l) for l in (w/f'{mode}-model-raw.jsonl').open()];assert len(model)==len(rows)*2
base=list(map(json.loads,(w/'own-baseline.jsonl').read_text().splitlines()))[old:]
if mode=='final':
 for a,x in zip(model,base):assert (a[3],len(a[2].encode()),h(a[2].encode()))==(x['exit'],x['bytes'],x['sha256'])
 print('all model digests match frozen baseline 544',flush=True)
with open(r.parent/'loom-workshop-r5/build.lock','w') as lock,(w/f'{mode}-records.jsonl').open('w') as archive,(w/f'{mode}-comparison.jsonl').open('w') as summary:
 try:
  for i,(name,o,text,exit,err) in enumerate(model):
   if i%32==0:fcntl.flock(lock,fcntl.LOCK_EX)
   v=rows[i//2];assert name==v['name']
   if mode=='original' and name not in json.loads((w/'retuned-names.json').read_text()):
    if i%32==31:fcntl.flock(lock,fcntl.LOCK_UN)
    continue
   b=brows[i//2]+b'\n';ar=text.encode()
   try:d=json.loads(b);key=d.get('batch','x')+'/'+d.get('start',name)
   except Exception:key='x/'+name
   c=subprocess.run([str(ref),key,o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=12,preexec_fn=cap)
   ok=(exit,ar)==(c.returncode,c.stdout) and exit in (0,2)
   e=expected[name,o];same=(int(e['exit']),int(e['bytes']),e['sha256'])==(exit,len(ar),h(ar))
   xs=list(map(json.loads,text.splitlines()));evs=[x for x in xs if x.get('kind')=='private-event'];last=xs[-1] if xs else {};proj=last.get('projection',{})
   ending='return' if 'result'in proj else 'stop' if 'stop'in proj else 'failure' if 'failure'in proj else 'pre-entry' if 'report'in last else 'document-error' if exit==2 else 'incomplete'
   detail=proj.get('stop',{});stop_event=next((x for x in reversed(evs) if 'stop'in x['terminal']),None)
   if stop_event:detail={**detail,'event':stop_event['event'],'site':stop_event['site'],'phase':stop_event['phase'],'after':stop_event['terminal']['stop'].get('after','')}
   if ending=='pre-entry':detail={'cause':last['report'].get('cause'),'locus':last['report'].get('locus',{}).get('kind','')}
   public={k:proj[k] for k in ('result','selected_debit','available') if k in proj}
   row=dict(name=name,observer=o,start_sha=h(b),model_exit=exit,bytes=len(ar),model_sha=h(ar),ref_exit=c.returncode,ref_sha=h(c.stdout),ref_bytes=len(c.stdout),ref_diagnostic_nonempty=bool(c.stderr.strip()),agree=ok,old_same=same,ending=ending,detail=detail,public=public)
   summary.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n');summary.flush()
   archive.write(json.dumps([name,o,text],ensure_ascii=False,separators=(',',':'))+'\n');archive.flush()
   counts['match' if ok else 'different']+=1;counts['old-same' if same else 'old-different']+=1
   if i%32==31:fcntl.flock(lock,fcntl.LOCK_UN)
   if (i+1)%100==0:print('progress',i+1,dict(counts),flush=True)
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
print(mode,'counts',dict(counts),'seconds',round(time.monotonic()-t,2))
