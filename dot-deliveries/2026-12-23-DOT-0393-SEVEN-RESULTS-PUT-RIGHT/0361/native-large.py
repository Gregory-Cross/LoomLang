import pathlib,json,sys,hashlib,subprocess,tempfile,resource,fcntl,time,gzip,base64,copy
from api import lib,start,DOC
from integrate import extract
q=pathlib.Path(sys.argv[1]);d=q/'delivery';exe=sys.argv[2];lock=sys.argv[3]
p=next((q/'inputs').rglob('2026-12-23-DOT-0332-INTEGERS-AND-FRACTIONS-CORRECTED'))
assert hashlib.sha256(pathlib.Path(exe).read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def archived(name):
 a=next(x for x in json.loads((p/'ARCHIVES.json').read_text()) if x['name']==name);c=b''.join(base64.b64decode((p/x['path']).read_bytes())for x in a['parts']);assert hashlib.sha256(c).hexdigest()==a['compressed_sha256'];b=gzip.decompress(c);assert hashlib.sha256(b).hexdigest()==a['uncompressed_sha256'];return list(map(json.loads,b.splitlines()))
old=archived('predictions.jsonl')
linked={x['key']:x for x in archived('native-extra.jsonl') if x.get('observer')=='linked-exact'}
runs=[];seen=set()
def add_raw(raw,key,W,C,E,shown,obs='ordinary',sample=None):
 runs.append(dict(raw=raw,key=key,W=W,C=C,E=E,shown=shown,observer=obs,sample=sample))
for x in map(json.loads,(d/'PROGRAMS-MODEL.jsonl').read_text().splitlines()):
 add_raw((d/(x['key']+'-START.json')).read_bytes(),x['key'],x['W'],x['C'],x['E'],x['expected'])
x=json.loads((d/'EXAMPLE-START.json').read_text());add_raw((d/'EXAMPLE-START.json').read_bytes(),'example-add',162,13,36,'zrow.0(5)')
for x in list(map(json.loads,(d/'REVIEW-CONTROLS.jsonl').read_text().splitlines()))+list(map(json.loads,(q/'new.jsonl').read_text().splitlines()))[:48]:
 raw=lib.encode(start(x['op'],lib.unpack(x['args']),x['key'],x['W'],x['C']))
 add_raw(raw,x['key'],x['W'],x['C'],x['E'],x['shown'])
for x in old:
 kind=x['kind'];op=x['op'];key=kind+'/'+op
 if not (x['key'] in linked or (x['cohort']=='right' and key not in seen)):continue
 if x['cohort']=='right':seen.add(key)
 entry='main' if kind=='integer' else 'frac_z_main'
 doc=extract(DOC,[entry],entry);doc['pool'].update(DOC['pool'])
 cmd=lib.unpack(x['cmd']);st=lib.make_start(doc,cmd,x['W'],x['C'],'old-'+x['key'],kind);st['selection']=[entry,'entry',1]
 obs='linked-exact' if x['key'] in linked else 'ordinary';sample=linked[x['key']]['expected_sample'] if obs=='linked-exact' else None
 add_raw(lib.encode(st),'old-'+x['key'],x['W'],x['C'],x['E'],x['shown'],obs,sample)
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3));resource.setrlimit(resource.RLIMIT_FSIZE,(67_108_864,67_108_864))
# run list deterministic; optional exact rerun IDs, no changed inputs
if len(sys.argv)>4:runs=[x for x in runs if x['key'] in sys.argv[4:]]
print('scheduled',len(runs),file=sys.stderr)
for x in runs:
 raw=x.pop('raw');st=json.loads(raw);key=st['batch']+'/'+st['start'];obs=x['observer']
 with open(lock,'rb') as l,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic()
  try:r=subprocess.run([exe,key,obs,'program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=5,preexec_fn=limit);rc=r.returncode
  except subprocess.TimeoutExpired:rc='TIMEOUT'
  wall=time.monotonic()-t;o.seek(0);b=o.read();e.seek(0);err=e.read();fcntl.flock(l,fcntl.LOCK_UN)
 W=C=E=0;pr=[];parse=True
 for ln in b.splitlines():
  try:
   row=json.loads(ln)
   if row['kind']=='private-event':W+=row['event_debit'][0];C+=row['event_debit'][1];E+=row['committed_prefix_after']-row['committed_prefix_before']
   elif row['kind']=='public-projection':pr.append(row['projection'])
  except (ValueError,TypeError,KeyError):parse=False
 pp=pr[0] if len(pr)==1 else {};val=pp.get('result');sample=[pp.get('selected_debit'),pp.get('available')] if obs=='linked-exact' else None
 shown=x['shown'];shown=int(shown) if isinstance(shown,str) and shown.isdigit() else shown
 ok=rc==0 and parse and val==shown and [W,C,E]==[x['W'],x['C'],x['E']] and sample==x['sample'] and not err
 print(json.dumps(dict(x,exit=rc,wall_s=wall,actual=[W,C,E],projection=val,observed_sample=sample,passed=ok,cap=len(b)>=67_108_864 or rc=='TIMEOUT',bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),input_sha256=hashlib.sha256(raw).hexdigest(),stderr=err.decode('utf8','backslashreplace')[:2000]),ensure_ascii=False),flush=True)
