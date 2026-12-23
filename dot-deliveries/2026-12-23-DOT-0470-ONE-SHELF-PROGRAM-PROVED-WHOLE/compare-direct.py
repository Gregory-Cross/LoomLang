import pathlib,json,hashlib,subprocess,resource,os
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery';root=q.parent
lean=root/'q0327/toolchain/lean-4.34.0-linux/bin/lean'
def lim():resource.setrlimit(resource.RLIMIT_AS,(8<<30,8<<30))
refs=[json.loads(x) for x in (d/'REFERENCE.jsonl').read_text().splitlines()]
starts=(d/'STARTS.jsonl').read_bytes().splitlines()+(d/'PLANT.jsonl').read_bytes().splitlines()
temp=q/'batch.jsonl';temp.write_bytes(b'\n'.join(starts)+b'\n')
env={**os.environ,'LEAN_PATH':str(q/'olean'),'LEAN_NUM_THREADS':'1'}
try:
 p=subprocess.run([str(lean),'-j1','-s131072','--run','Main.lean',str(temp)],cwd=q/'lean-src',env=env,capture_output=True,timeout=180,preexec_fn=lim)
 (d/'LEAN-DIRECT-STATUS.json').write_text(json.dumps(dict(exit=p.returncode,stderr=p.stderr.decode(errors='replace').replace(str(root),'<scratch>'),stdout_bytes=len(p.stdout),stdout_sha256=hashlib.sha256(p.stdout).hexdigest()),indent=2)+'\n')
 with (d/'LEAN-RUNS.jsonl').open('w') as out:
  for i,line in enumerate(p.stdout.splitlines()):
   try:
    a=json.loads(line);o=a['ordinary']['run'];ret=o['end']['result'];cost=[1000000-v for v in o['balances']];events=len(o['events']);r=refs[i]
    match=r['observed']==[{'result':ret},cost,events]
    z=dict(i=i,answer=ret,pair=cost,events=events,match=match,sha256=hashlib.sha256(line).hexdigest(),bytes=len(line))
   except Exception as e:z=dict(i=i,error=type(e).__name__,detail=str(e),excerpt=line[:200].decode(errors='replace').replace(str(root),'<scratch>'))
   out.write(json.dumps(z,ensure_ascii=False)+'\n')
except subprocess.TimeoutExpired as e:
 (d/'LEAN-DIRECT-STATUS.json').write_text(json.dumps(dict(timeout=True,partial_bytes=len(e.stdout or b'')),indent=2)+'\n')
