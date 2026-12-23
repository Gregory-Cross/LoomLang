import pathlib,sys,json,hashlib,subprocess
here=pathlib.Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
fail=0;n=0
for row in (here/'expected.jsonl').read_text().split('\n'):
 if not row:continue
 row=json.loads(row);b=(here/'documents'/(row['name']+'.json')).read_bytes();assert sha(b)==row['document'] and b.endswith(b'\n')
 doc=json.loads(b);raw=b[:-1]
 for o,want in row['answers'].items():
  try:
   p=subprocess.run([sys.argv[1],doc['batch']+'/'+doc['start'],o,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=20)
   match=p.returncode==want['exit'] and len(p.stdout)==want['bytes'] and sha(p.stdout)==want['sha256'] and not p.stderr
  except subprocess.TimeoutExpired:match=False
  print(row['name'],o,'MATCH' if match else 'DIFFERENT/TIMEOUT');fail+=not match;n+=1
print(n,'purchases',fail,'nonmatches; not a conformance qualification')
sys.exit(bool(fail))
