import pathlib,json,hashlib,subprocess,resource
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery';exe=q/'lean-src/.lake/build/bin/e3run'
def lim():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
refs=[json.loads(x) for x in (d/'REFERENCE.jsonl').read_text().splitlines()]
starts=(d/'STARTS.jsonl').read_bytes().splitlines()+(d/'PLANT.jsonl').read_bytes().splitlines()
with (d/'LEAN-RUNS.jsonl').open('w') as out:
 for i,raw in enumerate(starts):
  temp=q/'offer.jsonl';temp.write_bytes(raw+b'\n')
  try:
   p=subprocess.run([str(exe),str(temp)],capture_output=True,timeout=20,preexec_fn=lim)
   a=json.loads(p.stdout);o=a['ordinary']['run'];ret=o['end']['result'];cost=[1000000-v for v in o['balances']];events=len(o['events']);r=refs[i]
   match=r['observed']==[{'result':ret},cost,events]
   z=dict(i=i,exit=p.returncode,answer=ret,pair=cost,events=events,match=match,sha256=hashlib.sha256(p.stdout).hexdigest(),bytes=len(p.stdout),stderr_bytes=len(p.stderr))
  except Exception as e:z=dict(i=i,error=type(e).__name__,detail=str(e))
  out.write(json.dumps(z,ensure_ascii=False)+'\n');out.flush()
