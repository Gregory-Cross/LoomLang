"""Replay exact frozen generated starts against old-wire regular E3 evaluator."""
from fixtures import *
import argparse,fcntl,resource,subprocess,tempfile,time,collections
CAP=128*1024*1024
MEM=1<<30
def compact(x):return json.dumps(x,ensure_ascii=False,separators=(",",":"),sort_keys=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def read_pred():
 p=Path(__file__).resolve().parent
 return [json.loads(line) for f in sorted(p.glob("MODEL-PREDICTIONS-*.jsonl")) for line in f.open()]
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM))
 resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1))
def normalize(v):
 if type(v)==list and len(v)==3 and isinstance(v[0],str):
  return f"{v[0]}.{v[1]}({normalize(v[2])})"
 if type(v)==list:return "⟨"+",".join(str(normalize(x)) for x in v)+"⟩"
 return v
def capture(exe,raw,doc,observer,record):
 start=time.monotonic()
 with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
  incomplete=None;ec=None
  try:ec=subprocess.run([str(exe),doc["batch"]+"/"+doc["start"],observer,"program-stdin",str(len(raw))],input=raw,stdout=out,stderr=err,timeout=30,preexec_fn=limit).returncode
  except subprocess.TimeoutExpired:incomplete="timeout"
  elapsed=time.monotonic()-start
  size=out.tell();esize=err.tell()
  if size>=CAP+1 or esize>=CAP+1:incomplete="stream cap"
  elif ec is not None and ec<0:incomplete=f"signal {-ec}"
  out.seek(0);err.seek(0);diag=err.read(CAP+1)
  hh=hashlib.sha256();paid=[0,0];commits=0;lines=0;proj=None;last=None;first=None
  valid=True
  save=record and size<=120000
  full=[] if save else None
  for line in out:
   hh.update(line);lines+=1
   if save:full.append(line)
   if incomplete or ec!=0:continue
   try:
    r=json.loads(line)
    if r.get("kind")=="private-event":
     if first is None:first=r
     if r["committed_prefix_before"]!=commits:valid=False
     for i in (0,1):paid[i]+=r["event_debit"][i]
     commits=r["committed_prefix_after"]
     if r["committed_pair"]!=paid:valid=False
     last=r
    if r.get("kind")=="public-projection":proj=r["projection"]
   except (ValueError,KeyError,TypeError):valid=False
  if record and save:
   Path("records",doc["start"]+"-"+observer+".jsonl").write_bytes(b"".join(full))
  if record and first is not None and len(compact(first))<120000:
   Path("records",doc["start"]+"-"+observer+"-entry.json").write_text(compact(first)+"\n")
  ans=dict(exit=ec,incomplete=incomplete,stdout_sha256=hh.hexdigest(),stdout_bytes=size,stderr_sha256=sha(diag),stderr_bytes=esize,
           child_seconds=elapsed,lines=lines,paid=paid,commits=commits,projection=proj,record_consistent=valid)
  if diag:ans["diagnostic"]=diag[:3000].decode(errors="replace")
  return ans
def main():
 p=argparse.ArgumentParser();p.add_argument("evaluator");p.add_argument("--lock",required=True);p.add_argument("--phase",choices=("main","scale"),required=True);p.add_argument("--out",required=True);a=p.parse_args()
 exe=Path(a.evaluator).resolve();assert sha(exe.read_bytes())=="c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad"
 predictions={r["name"]:r for r in read_pred()}
 Path("records").mkdir(exist_ok=True)
 budget=200 if a.phase=="main" else 120
 active=0
 with Path(a.out).open("x") as log,open(a.lock,"a+b") as lk:
  for p in planned():
   name=p["name"];r=predictions[name]
   if (r["kind"]=="scale")!=(a.phase=="scale"):continue
   if r["model_status"]!="complete":
    log.write(compact(dict(name=name,status="NOT RUN",reason=r["model_status"]))+"\n");continue
   obj=p["obj"];assert sha(compact(value_json(obj)).encode())==r["input_encoding"]
   doc=document(obj,name,{"W":r["W"],"C":r["C"]});raw=(compact(doc)+"\n").encode()
   assert sha(raw)==r["start_sha256"]
   for observer in (("ordinary",) if a.phase=="scale" else ("ordinary","linked-exact")):
    if active>=budget:
     log.write(compact(dict(name=name,observer=observer,status="NOT RUN",reason="active budget"))+"\n");continue
    wait=time.monotonic()
    fcntl.flock(lk,fcntl.LOCK_EX)
    start=time.monotonic()
    try:
     ans=capture(exe,raw,doc,observer,name in ("empty-max-sparse","unit-max-sparse","bottleneck-max-sparse","bottleneck-hall-sparse","mutation-188","submaximum","missing-matching-edge"))
    finally:fcntl.flock(lk,fcntl.LOCK_UN)
    elapsed=time.monotonic()-start;active+=elapsed
    proj=ans.get("projection") or {}
    match=(ans["exit"]==0 and not ans["incomplete"] and ans["stderr_bytes"]==0 and ans["record_consistent"] and
           ans["paid"]==[r["W"],r["C"]] and ans["commits"]==r["E"] and proj.get("result")==normalize(r["model_result"]))
    if observer=="linked-exact":
     match=match and proj.get("selected_debit")==[1,0]
    ans.update(name=name,observer=observer,status="MATCH" if match else "CAP" if ans["incomplete"] else "DIFF",
             input_sha256=sha(raw),active_seconds=elapsed,lock_wait_seconds=start-wait)
    log.write(compact(ans)+"\n");log.flush()
    print(name,observer,ans["status"],ans["paid"],ans["commits"],ans["stdout_bytes"],flush=True)
 print("active seconds",active)
if __name__=="__main__":main()
