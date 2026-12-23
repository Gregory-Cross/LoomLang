"""Seal only after all active jobs finished or explicitly stopped; manifest written last."""
import pathlib,json,hashlib,subprocess,sys,datetime,os,fcntl,resource
P=pathlib.Path(__file__).resolve().parent;R=P.parent
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
with (R.parent/'loom-workshop-r5/build.lock').open('ab')as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 with (P/'PACK.log').open('w')as out:
  subprocess.run([sys.executable,'-B',str(P/'pack.py')],stdout=out,check=True,timeout=180)
 fcntl.flock(lock,fcntl.LOCK_UN)
for name in ('table.py','finish.py'):subprocess.run([sys.executable,'-B',str(P/name)],check=True,timeout=30)
# Corrected paths/limits, original reviewer bytes hashes retained in note.
a=P/'REVIEW-AUDIT.py'
t=a.read_text()
if "Path('q0426/reader-last100.jsonl')"in t:
 t=t.replace("p=Path('q0426/reader-last100.jsonl')","import sys\np=Path(sys.argv[1])")
 a.write_text(t)
note=P/'REVIEW.md';text=note.read_text()
if 'original independent text SHA'not in text:
 text+='\nAuthor note: original independent text SHA a7448f47eb69ef98167072004ba1762b194e3c404118d4cfb2b033d8610df636; original audit script SHA 9915ec7a89f59d9bae04f1a53746248a16cb585dc172b141c61dd324fd15634f. Only relative input path was normalized in both. Audit log unchanged; reproduce with extracted raw sample argument.\n'
 note.write_text(text)
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
(P/'END.utc').write_text(now+'\n')
# Input all hashes again, source binding list was previously sealed into shards.
d=json.loads((R/'public-inputs.json').read_bytes());assert len(d['files'])==438
for x in d['files']:
 b=(R/'inputs'/x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
# exclude no files except manifest; generated caches are an error.
r=[]
for x in sorted(P.rglob('*')):
 if x.is_file()and x.name!='OUTPUT_BINDINGS.json':
  b=x.read_bytes();b.decode('utf-8');assert '__pycache__'not in x.parts
  r.append({'path':x.relative_to(P).as_posix(),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
manifest=P/'OUTPUT_BINDINGS.json';manifest.write_text(json.dumps({'number':426,'status':'PARTIAL','files':r},indent=2)+'\n')
print('sealed',len(r),'bytes',sum(x['bytes']for x in r),'sha256',hashlib.sha256(manifest.read_bytes()).hexdigest())
