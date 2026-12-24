#!/usr/bin/env python3
"""Frozen independent and reference comparisons. No raw records published."""
import argparse,collections,csv,fcntl,hashlib,json,lzma,pathlib,resource,shlex,subprocess,tempfile,sys,os
import generate
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['archive','fresh']);ap.add_argument('--cmd',required=True);ap.add_argument('--ref');ap.add_argument('--out',required=True);ap.add_argument('--limit',type=int,default=10000);ap.add_argument('--from-index',type=int,default=0);a=ap.parse_args()
root=pathlib.Path.cwd(); base=root/'work/compiler/m2/editions/E4/tests'
obs=['ordinary','linked-exact']
def cap(): resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def sha(b):return hashlib.sha256(b).hexdigest()
def run(cmd,b,d,o):
 with tempfile.NamedTemporaryFile(dir=root,suffix='.json') as t:
  t.write(b);t.flush()
  argv=[v.replace('{observer}',o).replace('{key}',d['batch']+'/'+d['start']).replace('{bytes}',str(len(b))).replace('{file}',t.name) for v in shlex.split(cmd)]
  try:
   p=subprocess.run(argv,input=b,capture_output=True,timeout=12,preexec_fn=cap)
   return p.returncode,p.stdout,p.stderr
  except subprocess.TimeoutExpired as e:return 'timeout',e.stdout or b'',e.stderr or b''
def summary(k,p):
 n,b,e=p;return [n,len(b),sha(b),len(e),sha(e)]
def diff(p,q):
 aa=p[1].splitlines();bb=q[1].splitlines();i=next((i for i,(a,b) in enumerate(zip(aa,bb)) if a!=b),min(len(aa),len(bb)))
 if i>=len(aa) or i>=len(bb):return {'line':i+1,'fields':['length']}
 try:
  x,y=map(json.loads,(aa[i],bb[i]))
  fields=sorted(k for k in set(x)|set(y) if x.get(k)!=y.get(k))
 except Exception:fields=['text']
 return {'line':i+1,'fields':fields}
if a.mode=='archive':
 starts=[b+b'\n' for b in (base/'starts.jsonl').read_bytes().split(b'\n')[:-1]]
 setrows=list(csv.DictReader((base/'SET.tsv').open(),delimiter='\t'))
 expected={(r['name'],r['observer']):r for r in csv.DictReader((base/'expected.tsv').open(),delimiter='\t')}
 # keep archived records in memory for comparison; they are not exported
 records={(n,o):text.encode() for n,o,text in map(json.loads,lzma.open(base/'records.jsonl.xz','rt'))}
 it=((i,b,row['name'],o,int(expected[row['name'],o]['exit']),records[row['name'],o]) for i,(b,row) in enumerate(zip(starts,setrows)) for o in obs)
else:
 it=((i,(json.dumps(d,separators=(',',':'))+'\n').encode(),d['start'],obs[i%2],None,None) for i,d in enumerate(generate.starts()))
cnt=collections.Counter()
with open(a.out,'w') as out,open('../loom-workshop-r5/build.lock','w') as lock:
 for i,b,n,o,wx,wr in it:
  if not a.from_index<=i<a.limit:continue
  try:d=json.loads(b)
  except ValueError:d={'batch':'start','start':'unread'}
  fcntl.flock(lock,fcntl.LOCK_EX)
  try:
   actual=run(a.cmd,b,d,o)
   want=(wx,wr,b'') if a.mode=='archive' else run(a.ref,b,d,o)
  finally:fcntl.flock(lock,fcntl.LOCK_UN)
  v='match' if actual[0]==want[0] and actual[0] in (0,2) and actual[1]==want[1] else ('different' if actual[0] in (0,2) and want[0] in (0,2) else 'incomplete')
  cnt[v]+=1
  r={'name':n,'observer':o,'start_sha256':sha(b),'index':i,'verdict':v,'model':summary(n,actual),'target':summary(n,want)}
  if v!='match':r['departure']=diff(actual,want)
  out.write(json.dumps(r,separators=(',',':'))+'\n');out.flush()
print(dict(cnt))
