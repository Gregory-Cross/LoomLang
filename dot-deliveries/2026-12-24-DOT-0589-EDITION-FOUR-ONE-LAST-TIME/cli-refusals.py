import sys,pathlib,json,subprocess,tempfile,csv,hashlib
q=pathlib.Path(sys.argv[1]).resolve();a,b=map(int,sys.argv[2:4]);t=q/'archive/compiler/m2/editions/E4/tests'
exp={(r['name'],r['observer']):int(r['exit']) for r in csv.DictReader((t/'expected.tsv').open(),delimiter='\t')}
for i,raw in enumerate((t/'starts.jsonl').open('rb')):
 if not a<=i<b:continue
 d=json.loads(raw)
 for o in ['ordinary','linked-exact']:
  if exp[d['start'],o]!=2:continue
  with tempfile.NamedTemporaryFile(dir=q,delete=True) as f:
   f.write(raw);f.flush();p=subprocess.run(['node',str(q/'delivery/model/blind.mjs'),f.name,o],capture_output=True,timeout=10)
  prefix=next((s.decode() for l in p.stderr.split(b'\n') for s in (b'refused:',b'program:',b'document:',b'reader:') if l.startswith(s)),None)
  print(json.dumps(dict(index=i,name=d['start'],observer=o,exit=p.returncode,size=len(p.stdout),prefix=prefix,stderr_sha=hashlib.sha256(p.stderr).hexdigest(),match=p.returncode==2 and not p.stdout and prefix is not None)),flush=True)
