"""Bound final model and actual reference, full records compared in scratch, digest-only ledger."""
import pathlib,hashlib,csv,json,sys,subprocess,fcntl,resource,collections,time
r=pathlib.Path(sys.argv[1]);ref=pathlib.Path(sys.argv[2]);work=r/'work';delivery=r/'delivery';folder=work/'compiler/m2/editions/E4/tests'
mode=sys.argv[3] if len(sys.argv)>3 else 'final'
p=work/('final-added-starts.jsonl' if mode=='final' else 'added-starts.jsonl')
brows=p.read_bytes().split(b'\n')[:-1]
rows=list(csv.DictReader((work/'added-set.tsv').open(),delimiter='\t'))
expected={(v['name'],v['observer']):v for v in csv.DictReader((work/'added-expected.tsv').open(),delimiter='\t')}
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
h=lambda b:hashlib.sha256(b).hexdigest()
counts=collections.Counter();summary=[];t=time.monotonic()
# one pair at a time, exact raw bytes to reference; model CLI receives exact bytes file.
with open(r.parent/'loom-workshop-r5/build.lock','w') as lock,(work/f'{mode}-records.jsonl').open('w') as archive:
 for v,b in zip(rows,brows):
  b+=b'\n';name=v['name'];f=work/'actual-start.json';f.write_bytes(b)
  try:d=json.loads(b);key=d.get('batch','x')+'/'+d.get('start',name)
  except Exception:key='x/'+name
  for o in ('ordinary','linked-exact'):
   fcntl.flock(lock,fcntl.LOCK_EX)
   try:
    a=subprocess.run(['node',str(delivery/'model/blind.mjs'),str(f),o],capture_output=True,timeout=12,preexec_fn=cap)
    c=subprocess.run([str(ref),key,o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=12,preexec_fn=cap)
   finally:fcntl.flock(lock,fcntl.LOCK_UN)
   ok=(a.returncode,a.stdout)==(c.returncode,c.stdout) and a.returncode in (0,2)
   old=expected[name,o];oldmatch=(int(old['exit']),int(old['bytes']),old['sha256'])==(a.returncode,len(a.stdout),h(a.stdout))
   try:
    xs=list(map(json.loads,a.stdout.splitlines()));evs=[x for x in xs if x.get('kind')=='private-event'];last=xs[-1] if xs else {}
    proj=last.get('projection',{});ending='return' if 'result'in proj else 'stop' if 'stop'in proj else 'failure' if 'failure'in proj else 'pre-entry' if 'report'in last else 'document-error' if a.returncode==2 else 'incomplete'
    detail=proj.get('stop',{});stop_event=next((x for x in reversed(evs) if 'stop'in x['terminal']),None)
    if stop_event:detail={**detail,'event':stop_event['event'],'site':stop_event['site'],'phase':stop_event['phase'],'after':stop_event['terminal']['stop'].get('after','')}
    if ending=='pre-entry':detail={'cause':last['report'].get('cause'),'locus':last['report'].get('locus',{}).get('kind','')}
    public={k:proj[k] for k in ('result','selected_debit','available') if k in proj}
   except Exception:ending='unparsed';detail={};public={}
   summary.append(dict(name=name,observer=o,start_sha=h(b),model_exit=a.returncode,bytes=len(a.stdout),model_sha=h(a.stdout),ref_exit=c.returncode,ref_sha=h(c.stdout),ref_bytes=len(c.stdout),ref_diagnostic_nonempty=bool(c.stderr.strip()),agree=ok,old_same=oldmatch,ending=ending,detail=detail,public=public))
   counts['match' if ok else 'different']+=1;counts['old-same' if oldmatch else 'old-different']+=1
   # only in scratch, independently generated actual reference equal to model (or actual mismatch preserved)
   archive.write(json.dumps([name,o,a.stdout.decode('utf8')],ensure_ascii=False,separators=(',',':'))+'\n')
  if len(summary)%100==0:print('progress',len(summary),dict(counts),flush=True)
(work/f'{mode}-comparison.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in summary))
print(mode,'counts',dict(counts),'seconds',round(time.monotonic()-t,2))
