"""Serial comparison from sealed packed expected records with exact CLI bytes.
Use: python -B compare.py PACKED.json.xz.b64 POLICY EXECUTABLE [--limit N].
Never learns from the tested evaluator. Each result hashes stdout as delivered.
Timeout/error are incomplete, not matches. No shell/credentials/network."""
import argparse,json,base64,lzma,hashlib,subprocess,collections,pathlib,sys
def canon(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('archive');p.add_argument('policy',choices=['R+1','2(max+1)']);p.add_argument('evaluator');p.add_argument('--limit',type=int,default=2000);p.add_argument('--timeout',type=float,default=5);a=p.parse_args()
 raw=lzma.decompress(base64.b64decode(pathlib.Path(a.archive).read_text()))
 data=json.loads(raw);assert sha(canon(data['starts']))==data['starts_sha256'];assert sha(canon(data['records']))==data['records_sha256']
 docs={d['start']:d for d in data['starts'][:a.limit]};counts=collections.Counter()
 for e in data['records']:
  if e['policy']!=a.policy or e['start'] not in docs:continue
  d=docs[e['start']];b=canon(d);assert sha(b)==e['document_sha256']
  want=b''.join(canon(r) for r in e['records']);assert sha(want)==e['sha256'] and len(want)==e['bytes']
  try:r=subprocess.run([a.evaluator,d['batch']+'/'+d['start'],e['observer'],'program-stdin',str(len(b))],input=b,capture_output=True,timeout=a.timeout)
  except (subprocess.TimeoutExpired,OSError) as ex:
   print(json.dumps(dict(start=e['start'],observer=e['observer'],status='incomplete',fault=type(ex).__name__)));counts['incomplete']+=1;continue
  status='equal' if r.returncode==e['exit'] and r.stdout==want else 'difference' if r.returncode in (0,2) else 'incomplete'
  i=next((i for i,(x,y) in enumerate(zip(want,r.stdout)) if x!=y),min(len(want),len(r.stdout))) if status=='difference' else None
  counts[status]+=1
  print(json.dumps(dict(start=e['start'],observer=e['observer'],status=status,exit=r.returncode,expected_exit=e['exit'],stdout_sha256=sha(r.stdout),expected_sha256=e['sha256'],stdout_bytes=len(r.stdout),expected_bytes=e['bytes'],first_byte=i)))
 print(dict(counts),file=sys.stderr)
 return 0 if counts['equal']==2*len(docs) else 1
if __name__=='__main__':sys.exit(main())
