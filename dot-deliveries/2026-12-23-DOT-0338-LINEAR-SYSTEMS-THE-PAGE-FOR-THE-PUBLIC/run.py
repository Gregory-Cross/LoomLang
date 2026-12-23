"""One bounded reference capture, keeping the exact input alongside its record."""
import hashlib, json, pathlib, resource, subprocess, sys, time
if len(sys.argv)!=5: raise SystemExit("Usage: python3 run.py evaluator start.json new-record.jsonl ordinary|linked-exact")
exe,source,output,obs=sys.argv[1:]
if obs not in ("ordinary","linked-exact"): raise SystemExit("Unknown observer")
p=pathlib.Path(source);raw=p.read_bytes();doc=json.loads(raw)
def limit():
    resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
    resource.setrlimit(resource.RLIMIT_FSIZE,(8000000,8000000))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
if pathlib.Path(output).exists() or pathlib.Path(output+".receipt.json").exists() or pathlib.Path(output+".stderr").exists(): raise SystemExit("Output already exists")
rc=None;timed=False;t=time.monotonic()
with open(output,"xb") as out,open(output+".stderr","xb") as err:
    try: rc=subprocess.run([exe,doc["batch"]+"/"+doc["start"],obs,"program-stdin",str(len(raw))],input=raw,stdout=out,stderr=err,preexec_fn=limit,timeout=8).returncode
    except subprocess.TimeoutExpired: timed=True
body=pathlib.Path(output).read_bytes();diag=pathlib.Path(output+".stderr").read_bytes()
sha=lambda x:hashlib.sha256(x).hexdigest()
receipt={"start_sha256":sha(raw),"record_sha256":sha(body),"stderr_sha256":sha(diag),"observer":obs,"evaluator_sha256":sha(pathlib.Path(exe).read_bytes()),"exit":rc,"timeout":timed,"record_bytes":len(body),"elapsed_seconds":round(time.monotonic()-t,6)}
with open(output+".receipt.json","x") as f: json.dump(receipt,f,indent=2);f.write("\n")
if timed or rc!=0 or diag or len(body)>=8000000 or not body.endswith(b"\n"): raise SystemExit("Incomplete or refused before record; see receipt and stderr")
r=[json.loads(l) for l in body.splitlines()]
if not r or r[-1].get("kind")!="public-projection": raise SystemExit("No complete public result; see record")
print(json.dumps(r[-1]["projection"],ensure_ascii=False))
ev=[e for e in r if e["kind"]=="private-event"]
if ev: print("Paid [work,construction]",ev[-1]["committed_pair"],"commits",ev[-1]["committed_prefix_after"])
