import pathlib,json,hashlib,subprocess,sys,resource,time
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery';S=next((q/'inputs/cloud-deliveries').glob('*set-for-seven'))
sys.path.insert(0,str(S/'tools'));from writer import write
choices=json.loads((S/'tools/choices.json').read_text())
def lim():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
with (d/'READER-RESULTS.jsonl').open('w') as out:
 for raw in (d/'READER-STARTS.jsonl').read_bytes().splitlines(keepends=True):
  t=json.loads(raw);name=t['start']
  for obs in ['ordinary','linked-exact']:
   a=time.monotonic()
   try:
    r=subprocess.run([str(q/'image/evaluator'),t['batch']+'/'+name,obs,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=12,preexec_fn=lim)
    b=r.stdout;result='<no projection>';commit=None;count=len(b.splitlines())
    for l in b.splitlines():
     x=json.loads(l)
     if x.get('kind')=='public-projection':result=x['projection']
    # Public projection only. No private record payload or accesses.
    try:
     code,st,_=write(raw.decode(),obs,choices);mb=st.encode();model=dict(exit=code,bytes=len(mb),sha256=hashlib.sha256(mb).hexdigest());equal=code==r.returncode and mb==b
    except Exception as e:model={'error_type':type(e).__name__};equal=False
    row=dict(name=name,observer=obs,document_sha256=hashlib.sha256(raw).hexdigest(),exit=r.returncode,bytes=len(b),lines=count,sha256=hashlib.sha256(b).hexdigest(),result=result,model=model,exact=equal,seconds=time.monotonic()-a,stderr_sha256=hashlib.sha256(r.stderr).hexdigest())
   except subprocess.TimeoutExpired:row=dict(name=name,observer=obs,status='timeout')
   out.write(json.dumps(row,ensure_ascii=False)+'\n');out.flush()
