"""Run tutorial starts using exact UTF-8 bytes; compare captured record identities."""
import argparse,fcntl,hashlib,json,pathlib,resource,subprocess,tempfile,time
P=pathlib.Path
HERE=P(__file__).resolve().parent
CASES=("hello","cut","list-add","rules","rules-fallback","search","search-odd")
CAP=250000
def sha(b):return hashlib.sha256(b).hexdigest()
def bound():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1))
def render(x):
 return json.dumps(x,ensure_ascii=False,separators=(",",":"),sort_keys=True)
def capture(exe,case,obs,timeout):
 raw=(HERE/"programs"/(case+".json")).read_bytes();doc=json.loads(raw)
 assert doc["start"]==case
 key=doc["batch"]+"/"+doc["start"]
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  try:c=subprocess.run([str(exe),key,obs,"program-stdin",str(len(raw))],input=raw,stdout=o,stderr=e,timeout=timeout,preexec_fn=bound).returncode
  except subprocess.TimeoutExpired:raise SystemExit(f"{case}/{obs}: TIMEOUT (NOT COMPLETE)")
  o.seek(0);e.seek(0);stdout=o.read(CAP+1);stderr=e.read(CAP+1)
 if len(stdout)>CAP or len(stderr)>CAP:raise SystemExit(f"{case}/{obs}: stream cap, NOT COMPLETE")
 if c!=0 or stderr:raise SystemExit(f"{case}/{obs}: exit {c}, diagnostic {stderr.decode(errors='replace')}")
 rows=list(map(json.loads,stdout.splitlines()))
 if not rows or rows[-1]["kind"]!="public-projection" or not stdout.endswith(b"\n"):raise SystemExit(f"{case}/{obs}: incomplete record")
 events=[r for r in rows if r["kind"]=="private-event"]
 paid=[sum(r["event_debit"][i] for r in events) for i in (0,1)]
 assert paid==events[-1]["committed_pair"]
 projection=rows[-1]["projection"]
 x=dict(case=case,observer=obs,input_bytes=len(raw),input_sha256=sha(raw),stdout_bytes=len(stdout),stdout_sha256=sha(stdout),stderr_sha256=sha(stderr),projection=projection,paid=paid,paid_events=events[-1]["committed_prefix_after"],record_lines=len(rows))
 return x,stdout,stderr
def main():
 p=argparse.ArgumentParser();p.add_argument("evaluator");p.add_argument("case",choices=CASES+("all",));p.add_argument("--lock",required=True);p.add_argument("--out",required=True);p.add_argument("--record",action="store_true",help="author only: collect fresh candidates, without checking expected");a=p.parse_args()
 exe=P(a.evaluator).resolve();out=P(a.out)
 out.mkdir() # refuse pre-existing output, preserve evidence
 cases=CASES if a.case=="all" else (a.case,)
 expectations={} if a.record else {(x["case"],x["observer"]):x for x in json.loads((HERE/"EXPECTED.json").read_text())}
 results=[];bad=0;batch_start=0.;batch=0
 # Lock in bounded batches: no child may run >4 sec.
 with open(a.lock,"a+b") as lock:
  for case in cases:
   for obs in ("ordinary","linked-exact"):
    if not batch or time.monotonic()-batch_start>4.1:
     if batch:fcntl.flock(lock,fcntl.LOCK_UN)
     fcntl.flock(lock,fcntl.LOCK_EX);batch_start=time.monotonic();batch=0
    x,stdout,stderr=capture(exe,case,obs,min(4,4.8-(time.monotonic()-batch_start)));batch+=1
    stem=case+"-"+obs
    (out/(stem+".jsonl")).write_bytes(stdout);(out/(stem+".stderr")).write_bytes(stderr);results.append(x)
    equal=a.record or x==expectations[(case,obs)]
    if not equal:bad+=1
    print(f"{case} {obs}: paid {tuple(x['paid'])}; {x['paid_events']} commits; {render(x['projection'])}; "+("CAPTURED" if a.record else "MATCH" if equal else "DIFF"))
  fcntl.flock(lock,fcntl.LOCK_UN)
 (out/"summary.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n")
 if not a.record:print(f"{len(results)-bad}/{len(results)} exact capture identities and summaries agree")
 return 1 if bad else 0
if __name__=="__main__":raise SystemExit(main())
