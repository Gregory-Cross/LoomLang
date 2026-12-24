import pathlib,subprocess,json,hashlib,sys,fcntl,resource
p=pathlib.Path(sys.argv[1]);h=lambda b:hashlib.sha256(b).hexdigest()
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
base=json.loads((p/'delivery/reader-starts/zero-huge.json').read_text());base['grant']={'W':6,'C':1}
rows=[]
for x in (0,1):
 d=json.loads(json.dumps(base));d['start']='huge-'+str(x);d['pool']['x']=x
 b=(json.dumps(d,separators=(',',':'))+'\n').encode();f=p/'huge-start.json';f.write_bytes(b)
 for o in ('ordinary','linked-exact'):
  with open(p.parent/'loom-workshop-r5/build.lock','w') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   a=subprocess.run(['node',str(p/'delivery/model/blind.mjs'),str(f),o],capture_output=True,timeout=12,preexec_fn=cap)
   c=subprocess.run([str(p/'native-build/evaluator'),d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=12,preexec_fn=cap)
   fcntl.flock(lock,fcntl.LOCK_UN)
  ev=next(z for z in map(json.loads,a.stdout.splitlines()) if z.get('event')=='shl')
  q=ev['fragments'][0];check=ev['fragments'][1]
  good=q['requested']==([1016,1] if x==0 else [None,None]) and ev['deficits']==([1013,0] if x==0 else [None,None]) and ('work_certificate' in check)==bool(x)
  rows.append(dict(x=x,observer=o,source_sha=h(b),model_sha=h(a.stdout),reference_sha=h(c.stdout),agree=a.returncode==c.returncode and a.stdout==c.stdout,hand_agrees=good,route=q['e4_price']['route'],requested=q['requested'],deficits=ev['deficits'],certificate='work_certificate'in check))
print(json.dumps(rows,indent=2))
