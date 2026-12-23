"""Author Linux capture, no external source or mutable repo. Run from scratch."""
import pathlib,json,hashlib,subprocess,tempfile,resource,fcntl,time,sys,os
P=pathlib.Path
q=P(sys.argv[1]); workshop=P(sys.argv[2]); lock=P(sys.argv[3]); out=q/"raw"
out.mkdir(exist_ok=True)
inp=q/"inputs"; dirs=inp/"dot-deliveries"
sha=lambda x:hashlib.sha256(x).hexdigest()
exe=workshop/"build/evaluator"
assert sha(exe.read_bytes())=="c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad"
dep=json.load(open(next(dirs.glob("*0302*/evaluator/DEPENDENCIES.json"))))
assert len(dep["staged"])==18
for r in dep["staged"]:
 data=(workshop/"build"/r["path"]).read_bytes()
 assert sha(data)==r["sha256"] and len(data)==r["bytes"],r["path"]
sources=[]
for r in dep["files"]:
 if r["path"].startswith("compiler/m2/editions/E3/") and r["path"].endswith(".json") and not r["path"].endswith("checks.json"):
  data=(workshop/"prepared/public"/r["path"]).read_bytes()
  assert sha(data)==r["sha256"] and len(data)==r["bytes"],r["path"]
  sources.append(("E3",data))
assert len(sources)==200,len(sources)
for num,names,expected in [(281,"DOCUMENTS-*.jsonl",1215),(282,"STARTS.jsonl",100),(288,"DOCUMENTS.jsonl",30),(294,"DOCUMENTS.jsonl",12)]:
 files=sorted(dirs.glob(f"*{num}*/{names}"))
 before=len(sources)
 for f in files:
  sources.extend((str(num),line) for line in f.read_bytes().splitlines(keepends=True))
 assert len(sources)-before==expected,(num,len(sources)-before,expected)
ids=set(); manifest=[]
for group, data in sources:
 doc=json.loads(data); tag=(group,doc["batch"],doc["start"])
 assert tag not in ids,tag
 ids.add(tag); manifest.append((group,doc,data))
assert len(manifest)==1557
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 resource.setrlimit(resource.RLIMIT_FSIZE,(8000001,8000001))
def save(path,data):
 if path.exists():assert path.read_bytes()==data,path
 else:path.write_bytes(data);path.chmod(0o444)
def key(doc):return doc.get("fixture_key",doc["batch"]+"/"+doc["start"])+(("/"+doc["reading"]) if "reading" in doc else "")
print("verified evaluator, 18 staged locks, 200 E3 source locks, 1557 unique documents",flush=True)
with open(lock,"rb") as lk,(q/"capture-index.jsonl").open("x",buffering=1) as index:
 batch_start=0.; batch_runs=0
 for i,(group,doc,raw) in enumerate(manifest):
  framed=raw if raw.endswith(b"\n") else raw+b"\n"
  stem=f"{i:04d}"
  save(out/(stem+".input"),framed)
  for obs in ["ordinary","linked-exact"]:
   if batch_runs==0 or time.monotonic()-batch_start>4.1 or batch_runs>=200:
    if batch_runs:fcntl.flock(lk,fcntl.LOCK_UN)
    fcntl.flock(lk,fcntl.LOCK_EX); batch_start=time.monotonic();batch_runs=0
   with tempfile.TemporaryFile() as stdout,tempfile.TemporaryFile() as stderr:
    error=None; status=None
    try:status=subprocess.run([str(exe),key(doc),obs,"program-stdin",str(len(framed))],input=framed,stdout=stdout,stderr=stderr,timeout=min(4,4.8-(time.monotonic()-batch_start)),preexec_fn=limits).returncode
    except subprocess.TimeoutExpired:error="timeout"
    except OSError as e:error="launch-"+str(e.errno)
    batch_runs+=1
    stdout.seek(0);stderr.seek(0)
    body=stdout.read(8000001);diag=stderr.read(8000001)
    if len(body)>8000000 or len(diag)>8000000:error="stream limit"
    elif status is not None and status<0:error="signal "+str(-status)
    name=stem+"-"+obs
    save(out/(name+".stdout"),body);save(out/(name+".stderr"),diag)
    row=dict(group=group,batch=doc["batch"],start=doc["start"],id=name,observer=obs,exit=status,incomplete=error,input_sha256=sha(framed),stdout_sha256=sha(body),stdout_bytes=len(body),stderr_sha256=sha(diag),stderr_bytes=len(diag))
    index.write(json.dumps(row,separators=(",",":"))+"\n")
   if i%100==0 and obs=="linked-exact":print("documents",i+1,flush=True)
 fcntl.flock(lk,fcntl.LOCK_UN)
 print("finished",len(manifest)*2,flush=True)
