import pathlib,subprocess,json,hashlib,sys,fcntl,resource
p=pathlib.Path(sys.argv[1]);h=lambda b:hashlib.sha256(b).hexdigest()
expected={'zero-zero':('shl.zero',[16,1],[16,1],[0,0],0),'zero-huge':('shl.zero',[1016,1],[1016,1],[0,0],0),'positive-zero-short':('shl.natural',[23,None],[0,0],[22,0],None),'zero-wrong-kind':('shl.wrong-kind',[3,0],[3,0],[0,0],'option.0(⟨⟩)')}
sha={'zero-zero':'a8f256c06f6f3c9a7636fe6b325258d5a1154e505cf18723efea744bdd199d72','zero-huge':'0b4ada5bf64a1fc206f67a7b761ce3891b900a4c5ec6e95e4a89ab05a7b5e100','positive-zero-short':'02287a365c039408ce9ab6d03bbd683b2c70472b5fcac016782a6a80127097f8','zero-wrong-kind':'70610ef888aabc6e71d783cbd84a034b04b6eceb743204db1b92c2fd88bb57b7'}
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
rows=[]
for f in sorted((p/'delivery/reader-starts').glob('*.json')):
 b=f.read_bytes();assert h(b)==sha[f.stem];d=json.loads(b);route,quote,debit,avail,result=expected[f.stem]
 for o in ('ordinary','linked-exact'):
  with open(p.parent/'loom-workshop-r5/build.lock','w') as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   a=subprocess.run(['node',str(p/'delivery/model/blind.mjs'),str(f),o],capture_output=True,timeout=12,preexec_fn=cap)
   c=subprocess.run([str(p/'native-build/evaluator'),d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=12,preexec_fn=cap)
   fcntl.flock(lock,fcntl.LOCK_UN)
  xs=[json.loads(x) for x in a.stdout.splitlines()];event=next(x for x in xs if x.get('event')=='shl');q=event['fragments'][0];proj=xs[-1]['projection']
  pred=q['e4_price']['route']==route and q['requested']==quote and event['event_debit']==debit
  if result is not None:pred=pred and proj.get('result')==result
  else:pred=pred and proj.get('stop')=={'axis':'work'} and event['deficits']==[1,None]
  if o=='linked-exact':pred=pred and proj['available']==avail and proj['selected_debit']==debit
  rows.append(dict(name=f.stem,observer=o,start_sha=h(b),model_sha=h(a.stdout),reference_sha=h(c.stdout),model_exit=a.returncode,reference_exit=c.returncode,whole_agrees=a.returncode==c.returncode and a.stdout==c.stdout,reader_summary_agrees=pred,quote=q['requested'],debit=event['event_debit'],route=q['e4_price']['route'],phases=[z['phase'] for z in event['fragments']]))
print(json.dumps(rows,indent=2))
