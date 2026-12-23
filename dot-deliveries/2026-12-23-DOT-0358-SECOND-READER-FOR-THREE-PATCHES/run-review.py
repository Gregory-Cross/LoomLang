import subprocess,pathlib,json,time,hashlib,sys,resource,os
root=pathlib.Path(__file__).resolve().parent.parent
out=root/'delivery'
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
 resource.setrlimit(resource.RLIMIT_FSIZE,(8000000,8000000))
def sha(b):return hashlib.sha256(b).hexdigest()
def call(d,variant,observer):
 b=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 key=d['batch']+'/'+d['start']; argv=[str(root/(variant+'-build')/'evaluator'),key,observer,'program-stdin',str(len(b))]
 started=time.monotonic()
 with open(root/'capture.out','w+b') as a,open(root/'capture.err','w+b') as e:
  try:
   p=subprocess.run(argv,input=b,stdout=a,stderr=e,timeout=12,preexec_fn=cap);status=p.returncode
  except subprocess.TimeoutExpired:status='TIMEOUT'
  seconds=time.monotonic()-started
  a.seek(0);e.seek(0); data=a.read();err=e.read()
 records=[]
 try: records=[json.loads(q) for q in data.splitlines()]
 except ValueError:pass
 last=records[-1] if records else None
 return dict(status=status,time=round(seconds,6),bytes=len(data),sha256=sha(data),stderr_bytes=len(err),stderr_sha256=sha(err),stderr=err.decode(errors='replace')[:1000],last=last,checks=sum(1 for e in records for x in e.get('fragments',[]) if x.get('phase')=='LiveCheck'),livecheck_amounts=[sum(x[k] for k in ('rooms','values','growth')) for e in records for x in e.get('fragments',[]) if x.get('phase')=='LiveCheck']),data,err
def same(a,b):
 return (a['status'],a['sha256'],a['stderr_sha256'])==(b['status'],b['sha256'],b['stderr_sha256'])
mode=sys.argv[1]
docs=json.load(open(out/(mode+'.json')))
with open(out/(mode+'-results.jsonl'),'w') as log:
 for i,d in enumerate(docs):
  # Worst original chain stopped at first timeout; revised larger controls still measured. 
  obs=['ordinary','linked-exact'] if mode=='documents' else ['ordinary']
  for ob in obs:
   a,aa,ae=call(d,'original',ob) if not(mode=='performance' and int(d['start'][5:])>26) else ({'status':'NOT RUN beyond first bound'},b'',b'')
   b,bb,be=call(d,'repaired',ob)
   eq=same(a,b) if 'sha256' in a else None
   row={'start':d['start'],'observer':ob,'original':a,'repaired':b,'exact':eq}
   log.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n');log.flush()
   if eq is False or mode in ('controls','textcases') or (mode=='performance' and i in (0,5,7,8,12)):
    for v,vv,ve in [('original',aa,ae),('repaired',bb,be)]:
     (out/f'{d["start"]}-{ob}-{v}.out').write_bytes(vv);(out/f'{d["start"]}-{ob}-{v}.err').write_bytes(ve)
  if i%100==0: print(mode,i,flush=True)
