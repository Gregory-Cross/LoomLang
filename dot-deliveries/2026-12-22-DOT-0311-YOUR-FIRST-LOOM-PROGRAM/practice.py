"""One edited tutorial document, with no fixed expected digest comparison. Linux only."""
import argparse,fcntl,hashlib,json,pathlib,resource,subprocess,tempfile
p=argparse.ArgumentParser();p.add_argument("evaluator");p.add_argument("document");p.add_argument("--lock",required=True);p.add_argument("--out",required=True);a=p.parse_args()
out=pathlib.Path(a.out);out.mkdir()
raw=pathlib.Path(a.document).read_bytes();d=json.loads(raw)
if len(raw)>8000000:raise SystemExit("document too large")
cap=250000
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(cap+1,cap+1))
with open(a.lock,"a+b") as lock,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  rc=subprocess.run([str(pathlib.Path(a.evaluator).resolve()),d["batch"]+"/"+d["start"],"linked-exact","program-stdin",str(len(raw))],input=raw,stdout=o,stderr=e,timeout=4,preexec_fn=limit).returncode
 except subprocess.TimeoutExpired:raise SystemExit("TIMEOUT, not complete")
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
 o.seek(0);e.seek(0);body=o.read(cap+1);err=e.read(cap+1)
(out/"record.jsonl").write_bytes(body);(out/"stderr.txt").write_bytes(err)
if len(body)>cap or len(err)>cap or rc!=0 or err:raise SystemExit(f"not complete: exit={rc}, diagnostic={err.decode(errors='replace')}")
rows=list(map(json.loads,body.splitlines()))
if not rows or rows[-1].get("kind")!="public-projection" or not body.endswith(b"\n"):raise SystemExit("not a whole record")
print(json.dumps(rows[-1]["projection"],ensure_ascii=False,separators=(",",":"),sort_keys=True))
print("Practice result only (no expected hash comparison).")
