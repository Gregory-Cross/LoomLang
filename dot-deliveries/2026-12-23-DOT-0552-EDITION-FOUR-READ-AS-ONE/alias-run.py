import pathlib,subprocess,json,sys,fcntl,resource,hashlib,importlib.util,collections,time
p=pathlib.Path(sys.argv[1]);sp=importlib.util.spec_from_file_location('g',p/'delivery/fresh-generate.py');g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
h=lambda b:hashlib.sha256(b).hexdigest()
rows=[];count=collections.Counter();t=time.monotonic()
for i,op,arm,o,d in g.starts():
 if d['pool']['x']!=d['pool']['y']:continue
 b=(json.dumps(d,separators=(',',':'))+'\n').encode()
 alias=json.loads(json.dumps(d));alias['start']+='-alias';del alias['pool']['y'];alias['program']['definitions']['d']['sites']['b']=['literal','x']
 aa=(json.dumps(alias,separators=(',',':'))+'\n').encode();file=p/'alias-start.json';file.write_bytes(aa)
 with open(p.parent/'loom-workshop-r5/build.lock','w') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  ref0=subprocess.run([str(p/'native-build/evaluator'),d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=12,preexec_fn=cap)
  m=subprocess.run(['node',str(p/'delivery/model/blind.mjs'),str(file),o],capture_output=True,timeout=12,preexec_fn=cap)
  ref=subprocess.run([str(p/'native-build/evaluator'),alias['batch']+'/'+alias['start'],o,'program-stdin',str(len(aa))],input=aa,capture_output=True,timeout=12,preexec_fn=cap)
  fcntl.flock(lock,fcntl.LOCK_UN)
 agree=(m.returncode,m.stdout)==(ref.returncode,ref.stdout)
 c=(ref0.returncode,len(ref0.stdout),bool(ref0.stderr.strip()),agree,ref.returncode)
 count[c]+=1
 rows.append(dict(index=i,op=op,arm=arm,observer=o,original_sha=h(b),original_ref_exit=ref0.returncode,original_ref_bytes=len(ref0.stdout),original_ref_diagnostic_nonempty=bool(ref0.stderr.strip()),original_ref_diagnostic_sha=h(ref0.stderr),alias_sha=h(aa),model_exit=m.returncode,model_sha=h(m.stdout),ref_exit=ref.returncode,ref_sha=h(ref.stdout),agree=agree))
 if len(rows)%100==0:print('progress',len(rows),flush=True,file=sys.stderr)
(p/'alias.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rows))
print('aliases',len(rows),'summary',dict(count),'seconds',round(time.monotonic()-t,2))
