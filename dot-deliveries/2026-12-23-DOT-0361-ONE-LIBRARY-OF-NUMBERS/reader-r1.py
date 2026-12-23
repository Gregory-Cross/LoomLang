import json,pathlib,sys,hashlib,resource,tempfile,fcntl,subprocess
q=pathlib.Path(sys.argv[1]);d=q/'delivery';p=d/'reader';exe=sys.argv[2];lock=sys.argv[3]
assert hashlib.sha256(pathlib.Path(exe).read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
final=json.loads((d/'LIBRARY.json').read_text())['program']['definitions']
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3));resource.setrlimit(resource.RLIMIT_FSIZE,(67_108_864,67_108_864))
expect={'reduced':('qout.0(⟨zrow.1(2),2⟩)',[1912,143,290]),'zero-denom':('qout.1(⟨⟩)',[293,22,62]),'bad-shape':('qout.2(⟨⟩)',[100,8,27])}
for key,(val,price) in expect.items():
 x=json.loads((p/(key+'.json')).read_text());defs=x['program']['definitions']
 if 'frac_order_eq' in defs:
  a=defs.pop('frac_order_eq')
  for site in a['sites'].values():
   if site[0]=='local':site[1]='z_order_eq.'+site[1].split('.',1)[1]
  assert a==final['z_order_eq'];defs['z_order_eq']=a
 for name,definition in defs.items():
  for site in definition['sites'].values():
   if site[0]=='call' and site[1]=='frac_order_eq':site[1]='z_order_eq'
  if name!='main':assert definition==final[name],name
 raw=(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode();(p/(key+'-R1.json')).write_bytes(raw)
 with open(lock,'rb') as l,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX)
  r=subprocess.run([exe,x['batch']+'/'+x['start'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=5,preexec_fn=cap)
  o.seek(0);b=o.read();e.seek(0);err=e.read();fcntl.flock(l,fcntl.LOCK_UN)
 W=C=E=0;pr=None
 for ln in b.splitlines():
  a=json.loads(ln)
  if a['kind']=='private-event':W+=a['event_debit'][0];C+=a['event_debit'][1];E+=a['committed_prefix_after']-a['committed_prefix_before']
  if a['kind']=='public-projection':pr=a['projection']['result']
 ok=r.returncode==0 and not err and pr==val and [W,C,E]==price
 print(json.dumps(dict(key=key,exit=r.returncode,paid=[W,C,E],result=pr,expected=price,matched=ok,stdout_sha256=hashlib.sha256(b).hexdigest(),stdout_bytes=len(b),stderr=err.decode()),ensure_ascii=False))
 assert ok
