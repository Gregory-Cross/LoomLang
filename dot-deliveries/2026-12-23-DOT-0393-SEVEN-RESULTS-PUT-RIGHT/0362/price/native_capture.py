import hashlib,json,pathlib,resource,subprocess,tempfile,time
sha=lambda b:hashlib.sha256(b).hexdigest()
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
