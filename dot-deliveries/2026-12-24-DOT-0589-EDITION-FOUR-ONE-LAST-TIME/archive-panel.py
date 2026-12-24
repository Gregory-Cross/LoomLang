"""Digest-only actual reference and independent page evaluator, one at a time."""
import sys,pathlib,json,hashlib,csv,subprocess,base64,time,os,tempfile
q=pathlib.Path(sys.argv[1]).resolve();ref=pathlib.Path(sys.argv[2]).resolve();a,b=map(int,sys.argv[3:5])
t=q/'archive/compiler/m2/editions/E4/tests'
exp={(x['name'],x['observer']):x for x in csv.DictReader((t/'expected.tsv').open(),delimiter='\t')}
starts=(t/'starts.jsonl').open('rb')
p=subprocess.Popen(['node',str(q/'delivery/model-batch.mjs'),str(q/'delivery/model/blind.mjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
pref=(b'refused:',b'program:',b'document:',b'reader:')
def actual(raw,key,obs):
 with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err:
  inp.write(raw);inp.seek(0);proc=subprocess.Popen(['timeout','--kill-after=2s','40',str(ref),key,obs,'program-stdin',str(len(raw))],stdin=inp,stdout=subprocess.PIPE,stderr=err)
  h=hashlib.sha256();n=0;cap=False
  while True:
   data=proc.stdout.read(65536)
   if not data:break
   h.update(data);n+=len(data)
   if n>134217728:cap=True;proc.terminate();break
  proc.stdout.close();code=proc.wait(timeout=5);err.seek(0);e=err.read(65536)
  prefix=next((s.decode() for l in e.split(b'\n') for s in pref if l.startswith(s)),None)
  return dict(exit=code,size=n,sha256=h.hexdigest(),refusal=prefix,stderr_bytes=len(e),cap=cap)
try:
 for i,raw in enumerate(starts):
  if not a<=i<b:continue
  # The sealed run.py uses permissive JSON only for the independent launch key.
  doc=json.loads(raw);name=doc['start'];key=doc['batch']+'/'+name
  for obs in ['ordinary','linked-exact']:
   begin=time.monotonic()
   p.stdin.write(json.dumps(dict(raw=base64.b64encode(raw).decode(),observer=obs))+'\n');p.stdin.flush()
   output=p.stdout.readline()
   if not output:raise RuntimeError('model transport EOF')
   m=json.loads(output);r=actual(raw,key,obs);e=exp[name,obs]
   def exact(z):return z['exit']==int(e['exit']) and z['size']==int(e['bytes']) and z['sha256']==e['sha256'] and (z['exit']!=2 or z['refusal'] is not None)
   agreement=m['exit']==r['exit'] and m['size']==r['size'] and m['sha256']==r['sha256'] and (m['exit']!=2 or m['refusal'] and r['refusal']) and not r['cap']
   row=dict(index=i,name=name,observer=obs,start_sha=sha(raw),expected=dict(exit=int(e['exit']),size=int(e['bytes']),sha256=e['sha256']),model=m,reference=r,model_expected=exact(m),reference_expected=exact(r),agree=bool(agreement),seconds=round(time.monotonic()-begin,6))
   print(json.dumps(row,ensure_ascii=False),flush=True)
finally:
 p.stdin.close();p.stdout.close();p.wait(timeout=5)
