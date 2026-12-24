"""Run the original writer's successfully prepared cases whose exact reference gave exit2."""
import panel,sys,json,glob,collections,os,pathlib,hashlib,subprocess,time
q=panel.q;ed=sys.argv[1];lo,hi=map(int,sys.argv[2:])
os.environ.update(TREE=str(q/ed),WORK=str(q/('native-'+ed)))
(q/('native-'+ed)).mkdir(exist_ok=True)
sys.path.insert(0,str(q/'inputs/dot-deliveries/2026-12-23-DOT-0545-LAST-PLACE-WITH-REAL-PROGRAMS'))
import lab_linux as lab
rows=[json.loads(l) for f in sorted((q/'delivery').glob('BEFORE-'+ed+'-*.jsonl')) if not any(s in f.name for s in ['fresh','healthy']) for l in f.read_text().splitlines()]
raws=panel.panel(ed);groups=collections.defaultdict(list)
for r in rows:
 if r['writer']=='EMIT' and r['reference']==2:groups[r['code']].append(r)
for code,rs in sorted(groups.items())[lo:hi]:
 r=rs[0];raw=raws[int(r['id'])][-1];assert hashlib.sha256(raw).hexdigest()==r['sha256'];at=q/('native-'+ed)/'active';t=time.perf_counter()
 try:
  made=lab.texts(raw);at=lab.image(made,at)
 except Exception as e:
  for r in rs:print(json.dumps({'id':r['id'],'sha256':r['sha256'],'status':'BUILD_ERROR','error':str(e)[:240]}),flush=True)
  continue
 try:
  for r in rs:
   raw=raws[int(r['id'])][-1];assert hashlib.sha256(raw).hexdigest()==r['sha256'];source,_=lab.a1_emit.emit(raw,'production');assert hashlib.sha256(source).hexdigest()==code
   try:
    end,out,err,live=lab.run(at,raw,'ordinary',seconds=3)
    last=None
    try:last=json.loads(out.splitlines()[-1]).get('kind')
    except (IndexError,ValueError):pass
    print(json.dumps({'id':r['id'],'sha256':r['sha256'],'status':'TIMEOUT' if err=='timeout' else 'RUN','exit':end,'bytes':len(out),'record_sha256':hashlib.sha256(out).hexdigest(),'last_kind':last,'diagnostic':err[:180],'balanced':lab.balanced(live)}),flush=True)
   except Exception as exc:print(json.dumps({'id':r['id'],'sha256':r['sha256'],'status':'RUN_ERROR','error':type(exc).__name__+str(exc)[:150]}),flush=True)
 finally:at.unlink(missing_ok=True)
