"""Independent grant-neighborhood assertions from compact Lean output."""
import json,sys,subprocess,os,collections
from pathlib import Path
r=Path('/tmp/loom-q0598');d=r/'data/around.jsonl'
p=subprocess.run([sys.argv[1],'-j1','-s65536','--run','Compact598.lean',str(d)],cwd=r/'reference/lean/E4',env={**os.environ,'LEAN_PATH':str(r/'olean')},capture_output=True,check=True,timeout=60)
docs=list(map(json.loads,d.read_bytes().splitlines()));rs=list(map(json.loads,p.stdout.splitlines()));assert len(docs)==len(rs)==500
cnt=collections.Counter()
for doc,r in zip(docs,rs):
 kind=doc['start'].split('-',1)[1]
 ans=r['ordinary'];end=ans['end']
 expected=['cut','construction',['d','r',1]] if kind=='c-minus' else ['cut','work',['d','r',1]] if kind in ('w-minus','both-minus') else None
 ok=end==expected if expected else end[0]=='return'
 cnt[(kind,'match' if ok else 'difference')]+=1
 assert r['ordinary']==r['linked-exact']
print(sorted((k[0],k[1],v) for k,v in cnt.items()))
