"""38 previously outside texts; compare report/screen only with actual reference answer."""
import sys,pathlib,json,re,subprocess,hashlib,tempfile,collections,resource
import panel0553 as p,reader,nonbody
q=p.root;out=p.out;ev=pathlib.Path(sys.argv[3]).resolve();assert hashlib.sha256(ev.read_bytes()).hexdigest()=='eea5f67072f0fefebd120d7839e8237c3714d56078f7d3474d95b33f7adcc840';counts=collections.Counter();ledger=[]
for f in sorted((q/'compiler/m2/editions/E3/tests/documents').glob('*.json')):
 try:raw=f.read_bytes()[:-1];d=json.loads(raw)
 except Exception:continue
 if not p.no_rules(d):continue
 try:b=p.a1_emit.emit(raw,'production')[0]
 except Exception:continue
 try:reader.read(b,d);continue
 except Exception:pass
 try:m=nonbody.read(b,d)
 except Exception as e:counts['reader outside']+=1;ledger.append((f.name,'reader outside',str(e)));continue
 k=m['kind'];counts[k,'read']+=1
 for o in ('ordinary','linked-exact'):
  try:key=d.get('fixture_key') or d['batch']+'/'+d['start'];key.encode();assert '\0'not in key
  except Exception:key='start/unread'
  with tempfile.TemporaryFile() as out1,tempfile.TemporaryFile() as err:
   z=subprocess.run([str(ev),key,o,'program-stdin',str(len(raw))],input=raw,stdout=out1,stderr=err,timeout=10,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000)));out1.seek(0);err.seek(0);a=out1.read();e=err.read()
  # Only the observed reference status establishes admission decision, not guessed C body behavior.
  if k=='screened':ok=z.returncode==2 and not a and b'analysis as a live primitive operand' in e;tag='screen message'
  elif m['count']==1:
   try:rows=[json.loads(x) for x in a.splitlines()];ok=z.returncode==0 and not e and len(rows)==1 and rows[0].get('kind')=='pre-entry' and rows[0].get('report')==m['report'];tag='one report';pred=(json.dumps(dict(batch=d['batch'],kind='pre-entry',observer=o,report=m['report'],start=d['start']),sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode();counts['single-report byte comparison','exact' if pred==a and z.returncode==0 and not e else 'different']+=1
   except Exception:ok=False;tag='one report'
  else:ok=z.returncode==2 and not a and re.search(rb'\b'+str(m['count']).encode()+rb' pre-entry faults\b',e) is not None;tag='multiple count'
  counts[k,tag,'match' if ok else 'difference']+=1
  if not ok:ledger.append((f.name,o,k,tag,'difference',hashlib.sha256(a+e).hexdigest()))
print(repr(sorted(counts.items())),flush=True);(out/'NONBODY-LEDGER.json').write_text(json.dumps(ledger,indent=2)+'\n')
