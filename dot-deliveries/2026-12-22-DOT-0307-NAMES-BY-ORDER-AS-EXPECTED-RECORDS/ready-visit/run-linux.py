import json,sys,pathlib,hashlib,subprocess,resource,tempfile,fcntl
p=pathlib.Path(sys.argv[1]);exe=pathlib.Path(sys.argv[2]);lock=pathlib.Path(sys.argv[3]);out=pathlib.Path(sys.argv[4])
s=p.read_text(); docs=json.JSONDecoder().raw_decode(s)[0]; assert len(docs)==4
assert hashlib.sha256(exe.read_bytes()).hexdigest()=="c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad"
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8000001,8000001))
for ix,x in enumerate(docs):
 d=x["document"];d["start"]+=":"+x["phase"];raw=(json.dumps(d,separators=(",",":"))+"\n").encode();(out/("ready-"+str(ix)+".json")).write_bytes(raw)
 for obs in ("ordinary","linked-exact"):
  with open(lock,"rb") as l,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
   fcntl.flock(l,fcntl.LOCK_EX)
   try:
    try:status=subprocess.run([str(exe),d["batch"]+"/"+d["start"],obs,"program-stdin",str(len(raw))],input=raw,stdout=o,stderr=e,timeout=4,preexec_fn=limit).returncode
    except subprocess.TimeoutExpired:status="timeout"
   finally:fcntl.flock(l,fcntl.LOCK_UN)
   o.seek(0);e.seek(0);body=o.read(8000001);err=e.read(8000001)
  (out/("ready-"+str(ix)+"-"+obs+".stdout")).write_bytes(body);(out/("ready-"+str(ix)+"-"+obs+".stderr")).write_bytes(err)
  rows=[json.loads(z) for z in body.splitlines()]
  print(x["phase"],obs,status,"events",[(r.get("visit"),r.get("activation"),r.get("committed_prefix_after")) for r in rows if r.get("definition")=="f" and r.get("occurrence")=="t"],"projection",rows[-1].get("projection") if rows else None,"diagnostic",err.decode(errors="replace"))
