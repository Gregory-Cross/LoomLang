"""Actual native compile of exact emitted C, cache only byte-identical runtime units."""
import pathlib,sys,json,hashlib,subprocess,tempfile,time,importlib.util,os
q=pathlib.Path(sys.argv[1]).resolve()
sp=importlib.util.spec_from_file_location('shelf_driver',q/'delivery/run-shelf.py');s=importlib.util.module_from_spec(sp);sp.loader.exec_module(s)
sys.path.insert(0,str(q/'tree/compiler/m2/machine'));import a1_bundle,a1_emit
h=lambda b:hashlib.sha256(b).hexdigest()
rows=[x for x in json.loads((q/'delivery/CASES.json').read_bytes()) if x['cohort']=='primary']
which=int(sys.argv[2]);arm=sys.argv[3];row=rows[which]
d,b,claim=s.start(row,arm);r=dict(program=row['program'],id=row['id'],arm=arm,start_sha=h(b));a=time.monotonic()
def runcc(args,cwd):
 p=subprocess.run(args,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=50)
 if p.returncode:raise ValueError('gcc failure '+p.stderr.decode(errors='replace')[-600:].replace(str(q),'q0568'))
def main():
 src,meta=a1_bundle.bundle(b,'production',None,0)
 p=src.pop('program.c');r['text_sha']=h(p);r['text_bytes']=len(p)
 # cache key includes full byte digests of every common source/header
 binding={k:h(v) for k,v in src.items()};key=h(json.dumps(binding,sort_keys=True).encode());c=q/'native-cache'/key[:16]
 c.mkdir(parents=True,exist_ok=True)
 flags=['gcc','-std=c11','-O0','-fno-inline','-fno-lto','-Wall','-Wextra','-Werror','-isystem',str(q/'tree/compiler/m2/editions/E3/tests/linux')]
 if not (c/'COMPLETE.json').exists():
  for k,v in src.items():(c/k).write_bytes(v)
  for k in src:
   if k.endswith('.c'):runcc([*flags,'-c',k,'-o',k+'.o'],c)
  (c/'COMPLETE.json').write_text(json.dumps(binding,sort_keys=True))
 else:
  assert json.loads((c/'COMPLETE.json').read_text())==binding and all(h((c/k).read_bytes())==v for k,v in binding.items())
 with tempfile.TemporaryDirectory(dir=q) as tmp:
  t=pathlib.Path(tmp);(t/'program.c').write_bytes(p)
  runcc([*flags,'-I',str(c),'-c','program.c','-o','program.o'],t)
  runcc(['gcc','program.o',*[str(x) for x in sorted(c.glob('*.c.o'))],'-o','image'],t)
  r['compile_seconds']=round(time.monotonic()-a,5);r['binary_sha']=h((t/'image').read_bytes());r['runtime_binding']=key
  for obs in ['ordinary','linked-exact'] if row['id'].startswith('example-') else ['ordinary']:
   expected=next((json.loads(l) for f in q.glob('primary-*.jsonl') for l in f.open() if (lambda z:z['program']==r['program'] and z['id']==r['id'] and z['arm']==arm)(json.loads(l))),None)
   if expected is None or obs!='ordinary':expected=s.capture([s.ev,d['batch']+'/'+d['start'],obs,'program-stdin',str(len(b))],b,seconds=35)
   wire=a1_emit.prepare(b,obs)[1]
   with tempfile.TemporaryFile() as ready,tempfile.TemporaryFile() as live:
    env={'LOOM_M1_READY':str(ready.fileno()),'LOOM_M2_LIVE':str(live.fileno()),'LOOM_M2_CHALLENGE':'00112233445566778899aabbccddeeff'}
    z=s.capture([t/'image'],wire,seconds=35,env=env,fds=(ready.fileno(),live.fileno()))
    ready.seek(0);readyok=bool(ready.read());live.seek(0)
    try:x=json.load(live);closed=x['evidence']=='ok' and x['blocks_allocated']==x['blocks_freed'] and x['owners_acquired']==x['owners_released']
    except Exception:closed=False
   exact=z['complete'] and expected['complete'] and z['sha']==expected['sha'] and z['bytes']==expected['bytes'] and closed and readyok and z['exit']==0
   print(json.dumps(dict(**r,observer=obs,native=z,reference_sha=expected.get('sha'),reference_bytes=expected.get('bytes'),reference_seconds=expected.get('seconds'),ready=readyok,closed=closed,exact=exact)),flush=True)
try:main()
except Exception as ex:print(json.dumps(dict(**r,status='NOT RUN or incomplete',reason=str(ex)[:400].replace(str(q),'q0568'))),flush=True)
