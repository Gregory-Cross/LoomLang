import collections,hashlib,json,pathlib,subprocess,tempfile,sys,resource
import panel,machine
root=panel.root;out=panel.out;ev=pathlib.Path(sys.argv[3]).resolve();assert hashlib.sha256(ev.read_bytes()).hexdigest()=='eea5f67072f0fefebd120d7839e8237c3714d56078f7d3474d95b33f7adcc840'
counts=collections.Counter();ledger=[];steps=0;draw,_=panel.draws()
items=[('stored',p.stem,p.read_bytes()[:-1]) for p in sorted((root/'compiler/m2/editions/E3/tests/documents').glob('*.json'))]+[('drawn',str(i),(json.dumps(draw(i),ensure_ascii=False,separators=(',',':'))+'\n').encode()) for i in range(500)]
for kind,name,raw in items:
 try:d=json.loads(raw)
 except ValueError:continue
 if not panel.no_rules(d):continue
 try:t=panel.a1_emit.emit(raw,'production')[0];stage,why,m=panel.stage(t,d)
 except Exception:continue
 if not m:continue
 counts[kind,'structural']+=1
 try:events,end,sample,s=machine.Machine(m,d).run();steps+=s;counts[kind,'abstract complete']+=1
 except Exception as e:counts[kind,'unknown '+str(e)[:100]]+=1;ledger.append((kind,name,'UNKNOWN',str(e)[:100]));continue
 for obs in ('ordinary','linked-exact'):
  try:
   key=d.get('fixture_key') or d['batch']+'/'+d['start'];key.encode();assert '\0' not in key
  except (TypeError,KeyError,AttributeError,ValueError,AssertionError):key='start/unread'
  try:
   with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as err:
    p=subprocess.run([str(ev),key,obs,'program-stdin',str(len(raw))],input=raw,stdout=f,stderr=err,timeout=10,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000)))
    f.seek(0);record=f.read(8_000_001);err.seek(0);e=err.read(100)
   if p.returncode or e:counts[kind,'reference outside/abort']+=1;ledger.append((kind,name,obs,'reference outside/abort'));continue
   rr=[json.loads(l) for l in record.splitlines()]
   if not rr or rr[-1].get('kind')!='public-projection':counts[kind,'reference not entered']+=1;ledger.append((kind,name,obs,'reference not entered'));continue
   actual=[(x['site'],x['event'],tuple(x['event_debit']),tuple(x['committed_pair'])) for x in rr if x.get('kind')=='private-event']
   pr=rr[-1]['projection'];ending=('result',pr['result']) if 'result'in pr else ('stop',pr.get('stop',{}).get('axis'))
   checks=(actual==events,ending==end,obs=='ordinary' or (tuple(pr['selected_debit']),tuple(pr['available']))==sample)
   counts[kind,'compared']+=1;counts[kind,'all exact' if all(checks) else 'difference '+str(checks)]+=1
   if not all(checks):ledger.append((kind,name,obs,'differ '+str(checks),hashlib.sha256(record).hexdigest()))
  except Exception as e:counts[kind,'comparison unknown '+type(e).__name__]+=1;ledger.append((kind,name,obs,'comparison unknown '+type(e).__name__))
print('steps checked',steps,'counts',repr(sorted(counts.items())),flush=True)
(out/'EXEC-LEDGER.json').write_text(json.dumps(ledger,indent=2)+'\n')
