"""Recheck exact archived bytes + status, not just author's nonempty stderr rule."""
import pathlib,csv,json,lzma,hashlib,subprocess,sys,collections
q=pathlib.Path(sys.argv[1]);p=q/'tree/compiler/m2/editions/E4/tests';h=lambda b:hashlib.sha256(b).hexdigest();ev=q/'e4build/evaluator'
docs={json.loads(x)['start']:x+b'\n' for x in (p/'starts.jsonl').read_bytes().split(b'\n') if x}
rows=list(csv.DictReader((p/'SET.tsv').open(),delimiter='\t'))
assert len(rows)==len(docs) and all(h(docs[x['name']])==x['sha256'] for x in rows)
expected={(x['name'],x['observer']):x for x in csv.DictReader((p/'expected.tsv').open(),delimiter='\t')}
counts=collections.Counter();result=[]
for i,l in enumerate(lzma.open(p/'records.jsonl.xz','rt',encoding='utf8')):
 n,o,t=json.loads(l);r=t.encode();e=expected[n,o];assert h(r)==e['sha256'] and len(r)==int(e['bytes']);d=docs[n];a=json.loads(d);k=a['batch']+'/'+a['start']
 try:
  z=subprocess.run([str(ev.resolve()),k,o,'program-stdin',str(len(d))],input=d,capture_output=True,timeout=20)
  err=z.stderr;code=z.returncode;got=z.stdout
  complete=code==int(e['exit']) and got==r
  if code==2: 
   # Require nonempty diagnostic and distinguish any fatal abort words; exact wording not part of E4 for semantic errors.
   low=err.lower();diag=bool(err.strip()) and not any(s in low for s in (b'out of memory',b'fatal error',b'stack overflow',b'traceback',b'panic',b'killed',b'timeout',b'signal',b'exception'))
   status='refusal-with-diagnostic' if complete and diag else 'incomplete-or-diff'
  else:status='exact' if complete and code==0 and not err else 'incomplete-or-diff'
  counts[status]+=1;result.append(dict(name=n,observer=o,exit=code,expected_exit=int(e['exit']),bytes=len(got),sha=h(got),expected_sha=h(r),stderr_sha=h(err),stderr_bytes=len(err),status=status))
 except subprocess.TimeoutExpired:counts['timeout']+=1;result.append(dict(name=n,observer=o,status='timeout'))
print(len(docs),len(result),dict(counts))
(q/'SET-RESULTS.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in result))
