"""Run actual Lean operational fault copies; compare to bound healthy run, retain only masks."""
import hashlib,json,os,subprocess,sys,collections
from pathlib import Path
root=Path('/tmp/loom-q0598')
lean=sys.argv[1];first,last=map(int,sys.argv[2:4])
docs=(root/'data/fresh.jsonl').read_bytes().split(b'\n')[:600]+(root/'data/small.jsonl').read_bytes().split(b'\n')[:100]
docs=docs[first:last]
chunk=root/'data'/'mut-chunk.jsonl';chunk.write_bytes(b'\n'.join(docs)+b'\n')
def run(source):
 p=subprocess.run([lean,'-j1','-s65536','--run',source,str(chunk)],cwd=root/'reference/lean/E4',env={**os.environ,'LEAN_PATH':str(root/'olean')},capture_output=True,timeout=60)
 if p.returncode:raise RuntimeError(p.returncode,hashlib.sha256(p.stdout).hexdigest(),hashlib.sha256(p.stderr).hexdigest())
 a=list(map(json.loads,p.stdout.splitlines()));assert len(a)==len(docs);return a
try:
 h=run('Compact598.lean'); vs=run('Fault598.lean')
except Exception as e:
 print('ERROR',type(e).__name__,str(e));raise SystemExit(1)
for i,(d,base,row) in enumerate(zip(docs,h,vs),first):
 assert len(row)==13
 match=row[0]==base;mask=0;caps=0
 for j,r in enumerate(row[1:]):
  if r==base:continue
  if any(r[o]['end'][0]=='fuel-cap' for o in ('ordinary','linked-exact')):caps|=1<<j
  elif match:mask|=1<<j
 print(json.dumps(dict(i=i,sha256=hashlib.sha256(d).hexdigest(),zero_agrees=match,mask=mask,caps=caps),separators=(',',':')))
