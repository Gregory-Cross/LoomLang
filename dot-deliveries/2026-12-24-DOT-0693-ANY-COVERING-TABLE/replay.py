"""Bounded streaming ordinary result/check, without saving any event record."""
import sys,subprocess,pathlib,json,hashlib,time,tempfile,resource,os
exe=pathlib.Path(sys.argv[1]);f=pathlib.Path(sys.argv[2]);cap=int(sys.argv[3]);limit=int(sys.argv[4])
d=f.read_bytes();obj=json.loads(d);key=obj["batch"]+"/"+obj["start"]
h=hashlib.sha256();n=0;lines=0;last=None;paid=None;incomplete=None
t=time.monotonic()
resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))
with tempfile.TemporaryFile() as err:
 p=subprocess.Popen(["timeout",str(limit),str(exe),key,"ordinary","program-stdin",str(len(d))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err)
 p.stdin.write(d);p.stdin.close()
 for line in p.stdout:
  n+=len(line);lines+=1;h.update(line)
  if n>cap:
   incomplete="stream-cap";p.terminate();break
  try:q=json.loads(line)
  except ValueError:
   incomplete="partial-line";break
  if "committed_pair" in q:paid=q["committed_pair"]
  last=q
 p.stdout.close();rc=p.wait(timeout=10)
 err.seek(0);s=err.read(4096)
 result={"start":obj["start"],"start_sha256":hashlib.sha256(d).hexdigest(),"exit":rc,"bytes":n,"lines":lines,"stream_sha256":h.hexdigest(),"seconds":round(time.monotonic()-t,6),"cap_bytes":cap,"timeout_seconds":limit}
 if incomplete or rc:
  result["status"]=incomplete or ("timeout" if rc==124 else "incomplete-or-refused")
  result["stderr_bytes_at_most_4096"]=len(s)
 elif last and last.get("kind")=="pre-entry":
  result["status"]="pre-entry";result["report_cause"]=last.get("report",{}).get("cause")
 elif last and "projection" in last:
  q=last["projection"];result["status"]="complete";result["result"]=q.get("result");result["stop"]=q.get("stop");result["paid"]=paid
 else:result["status"]="missing-public-projection"
 print(json.dumps(result,separators=(",",":")),flush=True)
