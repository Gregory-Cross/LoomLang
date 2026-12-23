import run,harness as h,time,json
rows=list(map(json.loads,open(h.D/'CONVERSION.jsonl')))
for row in rows:
 if row['form']=='before' and row['name']=='prime-50digits':
  print(json.dumps(run.one(row),separators=(',',':')),flush=True)
time.sleep(5)
row=next(r for r in rows if r['form']=='before' and r['name']=='prime-200digits')
raw=(h.Q/'starts/prime-200digits-before.json').read_bytes();d=json.loads(raw)
out=dict(name=row['name'],form='before',input_sha256=h.sha(raw),expected=row['expected'],cap=600,ref=dict(exit=130,timeout=False,seconds=None,bytes=None,lines=None,sha256=None,result=None,status='INTERRUPTED_NO_TERMINAL_OR_DIGEST'))
h.fcntl.flock(h.lock,h.fcntl.LOCK_EX)
try:
 c,img,offer,hash=h.comp(raw,'ordinary');out['build']=c;out['c_sha']=hash
 if img:
  b=run.stream([str(img)],offer,600,img.parent,True);out['native']=b
  if b['settled']:b['cost']=[d['grant']['W']-b['settled'][0],d['grant']['C']-b['settled'][1]]
  out['equal']=False
finally:h.fcntl.flock(h.lock,h.fcntl.LOCK_UN)
print(json.dumps(out,separators=(',',':')),flush=True)
