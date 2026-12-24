"""Gate by actual independent reference's entry record, not second admission reader.
No raw record file retained or public. Compare only independently derived fields.
"""
import collections,hashlib,json,pathlib,subprocess,tempfile,sys,resource
import panel0553 as panel,reader,static_plus,machine
root=panel.root;out=panel.out;ev=pathlib.Path(sys.argv[3]).resolve();assert hashlib.sha256(ev.read_bytes()).hexdigest()=='eea5f67072f0fefebd120d7839e8237c3714d56078f7d3474d95b33f7adcc840';counts=collections.Counter();ledger=[];steps=0;peaks=[0]*4;dyn=collections.Counter();draw,_=panel.draws()
def reference(raw,d,obs):
 try:k=d.get('fixture_key') or d['batch']+'/'+d['start'];k.encode();assert '\0' not in k
 except Exception:k='start/unread'
 with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
  p=subprocess.run([str(ev),k,obs,'program-stdin',str(len(raw))],input=raw,stdout=f,stderr=e,timeout=10,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000)))
  f.seek(0);rawout=f.read(8_000_001);e.seek(0);err=e.read(100)
 if p.returncode==2 and not rawout and err and b'Fatal error' not in err:return 'document-refused',[],None
 if p.returncode or err:return 'aborted',[],None
 rr=[json.loads(l) for l in rawout.splitlines()]
 if len(rr)==1 and rr[0].get('kind')=='pre-entry':return 'pre-entry',rr,hashlib.sha256(rawout).hexdigest()
 first=next((x for x in rr if x.get('kind')=='private-event'),{})
 if first.get('event')!='entry' or not rr or rr[-1].get('kind')!='public-projection':return 'unknown admission',rr,None
 return 'admitted',rr,(hashlib.sha256(rawout).hexdigest(),rawout.splitlines(keepends=True)[-1])
def pkey(x):return None if x is None else (x['commit_ordinal'],x['activation'],x['site'],x['visit'])
items=[('stored',p.stem,p.read_bytes()[:-1]) for p in sorted((root/'compiler/m2/editions/E3/tests/documents').glob('*.json'))]+[('drawn',str(i),(json.dumps(draw(i),ensure_ascii=False,separators=(',',':'))+'\n').encode()) for i in range(500)]
for kind,name,raw in items:
 try:d=json.loads(raw)
 except ValueError:continue
 if not panel.no_rules(d):continue
 try:t=panel.a1_emit.emit(raw,'production')[0];m=reader.read(t,d);static_plus.check(m,d)
 except Exception:continue
 counts[kind,'structural+static']+=1;admitted=[]
 for obs in ('ordinary','linked-exact'):
  try:st,rr,digest=reference(raw,d,obs)
  except Exception as e:counts[kind,'reference unknown']+=1;continue
  counts[kind,'reference '+st]+=1
  if st=='admitted':admitted.append((obs,rr,digest))
 if not admitted:counts[kind,'no admitted observer']+=1;continue
 try:ma=machine.Machine(m,d);events,end,sample,s=ma.run();steps+=s;dyn.update(ma.counts);peaks=[max(a,b) for a,b in zip(peaks,ma.peaks)];counts[kind,'abstract complete']+=1
 except Exception as e:counts[kind,'abstract unknown '+str(e)[:100]]+=1;ledger.append((kind,name,'UNKNOWN',str(e)[:100]));continue
 for obs,rr,digest in admitted:
  digest,lastline=digest
  ac=[x for x in rr if x.get('kind')=='private-event'];actual=[(x['site'],x['event'],tuple(x['event_debit']),tuple(x['committed_pair'])) for x in ac];pr=rr[-1]['projection'];ending=('result',pr['result']) if 'result'in pr else ('stop',pr.get('stop',{}).get('axis'))
  checks=(actual==events,ending==end,obs=='ordinary' or (tuple(pr['selected_debit']),tuple(pr['available']))==sample)
  counts[kind,'compared']+=1;counts[kind,'all previous exact' if all(checks) else 'previous difference '+str(checks)]+=1
  # Verify exact paid identity from independent model, and formation names when formed.
  try:ap=[pkey(x['terminal'].get('commit')) for x in ac];pc=ap==ma.paid
  except Exception:pc=False
  counts[kind,'paid identity exact' if pc else 'paid identity difference']+=1
  commits=[x for x in ac if x.get('terminal',{}).get('commit') is not None];form_ok=True;operand_ok=True;nform=0;narg=0
  if len(commits)==len(ma.witness):
   for x,w in zip(commits,ma.witness):
    if w['formation'] is not None:
     nform+=1;pub=next((f.get('publication') for f in x['fragments'] if f.get('phase')=='Commit'),None);form_ok &= isinstance(pub,dict) and pub.get('reference')==w['formation']
    operands=x.get('source',{}).get('operands')
    if isinstance(operands,list) and len(operands)==len(w['operands']):
     for a,(evv,ref) in zip(operands,w['operands']):
      if 'paid_event' in a and 'reference' in a:
       narg+=1;operand_ok &= pkey(a['paid_event'])==evv and a['reference']==ref
  else:form_ok=operand_ok=False
  counts[kind,'formed witness compared']+=nform;counts[kind,'operand witness compared']+=narg;counts[kind,'formation exact' if form_ok else 'formation difference']+=1;counts[kind,'operand exact' if operand_ok else 'operand difference']+=1
  proj=dict(later_readable_state={},public_actions=[]);proj[end[0]]=end[1] if end[0]=='result' else {'axis':end[1]}
  if obs=='linked-exact':proj.update(selected_debit=list(sample[0]),available=list(sample[1]))
  prediction=dict(batch=d['batch'],kind='public-projection',observer=obs,private_projection_accesses=[dict(x,observer=obs) for x in ma.accesses],projection=proj,start=d['start'])
  proj_ok=(json.dumps(prediction,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()==lastline;counts[kind,'projection line exact' if proj_ok else 'projection line difference']+=1
  if not(all(checks) and pc and form_ok and operand_ok and proj_ok):ledger.append((kind,name,obs,'difference',str(checks),pc,form_ok,operand_ok,proj_ok,digest))
print('steps',steps,'peak tickets/sets/positions/subjects',peaks,'dynamic',dict(dyn),'counts',repr(sorted(counts.items())),flush=True)
(out/'EXEC-LEDGER.json').write_text(json.dumps(ledger,indent=2)+'\n')
