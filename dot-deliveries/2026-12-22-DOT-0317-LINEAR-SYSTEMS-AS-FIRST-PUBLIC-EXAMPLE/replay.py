"""Run all finite starts on the regular old-wire Linux evaluator, serial bounded captures."""
import argparse,fcntl,hashlib,json,pathlib,resource,subprocess,tempfile,time
P=pathlib.Path;HERE=P(__file__).resolve().parent
MEM=1<<30;CAP=8000000
sha=lambda b:hashlib.sha256(b).hexdigest()
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1))
def encode(x):return json.dumps(x,ensure_ascii=False,separators=(",",":"),sort_keys=True)
def capture(exe,raw,doc,observer,timeout):
 with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
  incomplete=None;exit_code=None
  try:exit_code=subprocess.run([str(exe),doc["batch"]+"/"+doc["start"],observer,"program-stdin",str(len(raw))],input=raw,stdout=out,stderr=err,timeout=timeout,preexec_fn=limit).returncode
  except subprocess.TimeoutExpired:incomplete="timeout"
  out.seek(0);err.seek(0);body=out.read(CAP+1);diag=err.read(CAP+1)
 if len(body)>CAP or len(diag)>CAP:incomplete="stream cap"
 if exit_code is not None and exit_code<0:incomplete=f"signal {-exit_code}"
 return body,diag,exit_code,incomplete
def normalize(v):
 if type(v)==list and len(v)==3 and isinstance(v[0],str):
  # model Case encoded [choice,tag,payload]
  return f"{v[0]}.{v[1]}({normalize(v[2])})"
 if type(v)==list:return "⟨"+",".join(str(normalize(x)) for x in v)+"⟩"
 return v
def system(doc,scope):
 pool=doc["pool"];seen={}
 def dec(k):
  if k in seen:return seen[k]
  x=pool[k]
  if type(x)==int:y=x
  elif x[0]=="tuple":y=[dec(a) for a in x[1]]
  elif x[0]=="case":y=[x[1],x[3],dec(x[4])]
  elif x[0]=="natural":y=int(x[2][::-1],2)
  else:raise ValueError(x)
  seen[k]=y;return y
 x=dec(doc["admissions"][doc["offered"][0]])
 return x[:2 if scope=="scalar" else 4]
def main():
 p=argparse.ArgumentParser();p.add_argument("evaluator");p.add_argument("--lock",required=True);p.add_argument("--out",required=True);p.add_argument("--record",action="store_true");a=p.parse_args()
 exe=P(a.evaluator).resolve();output=P(a.out);output.mkdir()
 if a.record:assert sha(exe.read_bytes())=="c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad"
 predictions=json.loads((HERE/"MODEL-PREDICTIONS.json").read_bytes())
 expected={} if a.record else {(x["start"],x["observer"]):x for x in json.loads((HERE/"EXPECTED.json").read_bytes())}
 results=[];fail=0;batch=0;begin=0.
 with open(a.lock,"a+b") as lock:
  for pred in predictions:
   name=pred["start"];raw=(HERE/"starts"/(name+".json")).read_bytes();doc=json.loads(raw)
   assert sha(raw)==pred["input_sha256"] and doc["start"]==name
   sv=system(doc,pred["scope"])
   assert sha(encode(sv).encode())==pred["system_sha256"]
   for observer in ("ordinary","linked-exact"):
    if not batch or time.monotonic()-begin>4.1:
     if batch:fcntl.flock(lock,fcntl.LOCK_UN)
     fcntl.flock(lock,fcntl.LOCK_EX);begin=time.monotonic();batch=0
    body,diag,exit_code,incomplete=capture(exe,raw,doc,observer,min(4,4.8-(time.monotonic()-begin)));batch+=1
    stem=name+"-"+observer
    (output/(stem+".jsonl")).write_bytes(body);(output/(stem+".stderr")).write_bytes(diag)
    r=dict(start=name,observer=observer,input_sha256=sha(raw),stdout_sha256=sha(body),stdout_bytes=len(body),stderr_sha256=sha(diag),stderr_bytes=len(diag),exit=exit_code,incomplete=incomplete,system_sha256=sha(encode(sv).encode()))
    equal=False
    if incomplete or exit_code!=0 or diag:
     r["diagnostic"]=diag.decode(errors="replace")[:1000]
    else:
     rows=list(map(json.loads,body.splitlines()))
     if rows and rows[-1].get("kind")=="public-projection" and body.endswith(b"\n"):
      events=[x for x in rows if x["kind"]=="private-event"]
      paid=[sum(e["event_debit"][i] for e in events) for i in (0,1)]
      commits=events[-1]["committed_prefix_after"];projection=rows[-1]["projection"]
      assert paid==events[-1]["committed_pair"]
      result=projection.get("result");outcome="work-stop" if projection.get("stop",{}).get("axis")=="work" else "solution" if result=="solution.0(⟨⟩)" else "contradiction" if result=="contradiction.0(⟨⟩)" else "refused" if result in ("truth.0(⟨⟩)","option.0(⟨⟩)") else "unexpected"
      r.update(outcome=outcome,paid=paid,commits=commits,projection=projection,lines=len(rows))
      equal=outcome==pred["oracle"] and paid==pred["paid"] and commits==pred["events"]
      if outcome!="work-stop":equal=equal and result==normalize(pred["model_result"])
      elif observer=="linked-exact":equal=equal and projection["selected_debit"]==[0,0]
      if not a.record:equal=equal and r==expected[(name,observer)]
      if name=="scalar-unit" and observer=="linked-exact":
       (output/"scalar-last-event.json").write_text(json.dumps(events[-1],ensure_ascii=False,indent=2)+"\n")
    if not equal:fail+=1
    results.append(r)
    print(f"{name} {observer}: {r.get('outcome','diagnostic')} {r.get('projection',{}).get('result',r.get('projection',{}).get('stop'))}, paid {r.get('paid')}, commits {r.get('commits')}; "+("MATCH" if equal else "DIFF"),flush=True)
  fcntl.flock(lock,fcntl.LOCK_UN)
 # Separately validate exact value identity, not hashes alone.
 def get_sys(n):
  doc=json.loads((HERE/"starts"/(n+".json")).read_bytes());return system(doc,"full")
 intended=get_sys("full-unit");changed=get_sys("full-system-substitution")
 bind=dict(intended=intended,substituted=changed,exact_system_equal=intended==changed,
           intended_sha256=sha(encode(intended).encode()),substituted_sha256=sha(encode(changed).encode()))
 assert not bind["exact_system_equal"]
 (output/"SYSTEM-BINDING.json").write_text(json.dumps(bind,indent=2)+"\n")
 print("external exact system comparison full-unit vs full-system-substitution:",bind["exact_system_equal"],flush=True)
 (output/"results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n")
 print(f"{len(results)-fail}/{len(results)} records match frozen predictions"+(" and exact captures" if not a.record else ""),flush=True)
 return bool(fail)
if __name__=="__main__":raise SystemExit(main())
