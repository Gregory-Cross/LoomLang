"""Actual regular Linux E3 observer. Frozen model and source hashes first.
Group bounded captures under one serial lock; checkpoint after every purchase.
"""
import argparse,fcntl,hashlib,json,pathlib,resource,subprocess,tempfile,time
from campaign import offer,invalid_controls
from guard_io import compact,sha
MEM=1<<30;CAP=8000000
def lim():
 resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1))
def capture(exe,raw,doc):
 start=time.monotonic()
 with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as er:
  code=None;problem=None
  try:code=subprocess.run([str(exe),doc["batch"]+"/"+doc["start"],"ordinary","program-stdin",str(len(raw))],input=raw,stdout=out,stderr=er,timeout=2,preexec_fn=lim).returncode
  except subprocess.TimeoutExpired:problem="timeout"
  osize=out.tell();esize=er.tell();out.seek(0);er.seek(0);b=out.read(CAP+1);e=er.read(CAP+1)
  if osize>CAP or esize>CAP:problem="stream-cap"
  elif code is not None and code<0:problem=f"signal-{abs(code)}"
  ans={"exit":code,"stdout_sha":sha(b),"stdout_bytes":len(b),"stderr_sha":sha(e),"stderr_bytes":len(e),"child_seconds":time.monotonic()-start}
  if e:ans["diagnostic"]=e[:1000].decode(errors="replace")
  if problem or code!=0 or e or not b.endswith(b"\n"):return ans|{"status":"unknown","problem":problem or "fatal-or-incomplete"}
  try:rows=[json.loads(l) for l in b.splitlines()]
  except (ValueError,UnicodeError):return ans|{"status":"unknown","problem":"record decode"}
  paid=[0,0,0];p=[];pre=[];last=None
  for r in rows:
   if r.get("kind")=="private-event":
    if paid[2]!=r["committed_prefix_before"]:return ans|{"status":"unknown","problem":"prefix"}
    paid[0]+=r["event_debit"][0];paid[1]+=r["event_debit"][1];paid[2]=r["committed_prefix_after"];last=r
    if r["committed_pair"]!=paid[:2]:return ans|{"status":"unknown","problem":"paid-pair"}
   elif r.get("kind")=="public-projection":p.append(r["projection"])
   elif r.get("kind")=="pre-entry":pre.append(r["report"])
  if len(pre)==1 and not p and paid==[0,0,0]:return ans|{"status":"pre-entry","paid":paid,"width":None,"cause":pre[0]["cause"]}
  if len(p)!=1:return ans|{"status":"unknown","problem":"projection count"}
  z=p[0];w=None
  if "result" in z:status="return";r=z["result"];w=max(1,r.bit_length()) if type(r) is int else 1
  elif "failure" in z:status="unmatched"
  elif "stop" in z:
   axis=z["stop"].get("axis");status={"W":"work","C":"construction","work":"work","construction":"construction"}.get(axis,"external")
  else:return ans|{"status":"unknown","problem":"ending"}
  return ans|{"status":status,"paid":paid,"width":w,"lines":len(rows)}
def inside(b,o):
 if not b or o["status"] in ("unknown","pre-entry"):return None
 p=b["prefix"];q=o["paid"];w=o["width"];v=b["result_width"]
 return all(a<=x<=c for a,x,c in zip(p[0],q,p[1])) and (w is None or v is not None and v[0]<=w<=v[1])
def main():
 ap=argparse.ArgumentParser();ap.add_argument("evaluator");ap.add_argument("--lock",required=True);ap.add_argument("--out",required=True);a=ap.parse_args()
 exe=pathlib.Path(a.evaluator).resolve();assert sha(exe.read_bytes())=="c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad"
 models=[json.loads(l) for l in open("MODEL.jsonl")]
 p=pathlib.Path(a.out);done={r["i"] for r in map(json.loads,p.open())} if p.exists() else set()
 active=sum(r.get("active_seconds",0) for r in map(json.loads,p.open())) if p.exists() else 0
 with p.open("a") as out,open(a.lock,"a+b") as lk:
  locked=False
  try:
   batch=0;t=0
   for r in models:
    i=r["i"]
    if i in done:continue
    if active>=420:
     out.write(compact({"i":i,"status":"NOT RUN","problem":"active cap"}).decode());continue
    if "sha" not in r:
     out.write(compact({"i":i,"status":"NOT RUN","problem":"model cap before binding"}).decode());continue
    kind,doc,raw=offer(i);assert sha(raw)==r["sha"]
    if not locked or batch>=100 or time.monotonic()-t>=4.5:
     if locked:fcntl.flock(lk,fcntl.LOCK_UN)
     wait=time.monotonic();fcntl.flock(lk,fcntl.LOCK_EX);t=time.monotonic();locked=True;batch=0
     if t-wait>1:print("lock wait",t-wait,flush=True)
    start=time.monotonic()
    z=capture(exe,raw,doc)
    z.update(i=i,shape=kind,input_sha=r["sha"],inside_a=inside(r.get("a",{}).get("bounds"),z),inside_b=inside(r.get("b",{}).get("bounds"),z))
    z["model_match"]=z["status"]!="unknown" and r.get("model")==[z["status"],z.get("paid"),z.get("width")]
    elapsed=time.monotonic()-start;active+=elapsed;z["active_seconds"]=elapsed
    out.write(compact(z).decode());out.flush();batch+=1
    if i%250==249:print(i+1,"active",active,flush=True)
    if elapsed>=4.0 and locked:
     fcntl.flock(lk,fcntl.LOCK_UN);locked=False
  finally:
   if locked:fcntl.flock(lk,fcntl.LOCK_UN)
 print("active",active,flush=True)
if __name__=="__main__":main()
