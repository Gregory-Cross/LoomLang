#!/usr/bin/env python3
# Compare a frozen evaluator against bound stored records without exporting raw records.
import argparse, collections, csv, hashlib, json, lzma, os, pathlib, shlex, subprocess, tempfile
ap=argparse.ArgumentParser()
ap.add_argument('--cmd',required=True)
ap.add_argument('--seconds',type=int,default=4)
ap.add_argument('--out',required=True)
ap.add_argument('--private',required=True)
args=ap.parse_args()
root=pathlib.Path(__file__).parent/'compiler/m2/editions/E4/tests'
doc=list((root/'starts.jsonl').open('rb'))
rows=list(csv.DictReader((root/'SET.tsv').open(),delimiter='\t'))
wants={(x['name'],x['observer']):x for x in csv.DictReader((root/'expected.tsv').open(),delimiter='\t')}
stored={}
for l in lzma.open(root/'records.jsonl.xz','rt'):
 n,o,t=json.loads(l)
 stored[n,o]=t.encode()
sha=lambda b:hashlib.sha256(b).hexdigest()
cnt=collections.Counter()
with open(args.out,'w') as fo,open(args.private,'w') as priv:
 fo.write('name\tobserver\tset\tverdict\texpected_exit\tactual_exit\texpected_bytes\tactual_bytes\texpected_sha256\tactual_sha256\n')
 for b,row in zip(doc,rows):
  d=json.loads(b)
  n=row['name']
  for o in ('ordinary','linked-exact'):
   k=n,o
   w=wants[k]
   expected=stored[k]
   with tempfile.NamedTemporaryFile(dir=pathlib.Path(__file__).parent,suffix='.json',delete=False) as t:
    t.write(b); path=t.name
   cmd=[s.replace('{observer}',o).replace('{key}',d['batch']+'/'+d['start']).replace('{bytes}',str(len(b))).replace('{file}',path) for s in shlex.split(args.cmd)]
   try:
    q=subprocess.run(cmd,input=b,capture_output=True,timeout=args.seconds)
    exitcode=q.returncode;out=q.stdout;err=q.stderr
   except subprocess.TimeoutExpired as e:
    exitcode='timeout';out=e.stdout or b'';err=e.stderr or b''
   finally:os.unlink(path)
   verdict='match' if exitcode==int(w['exit']) and out==expected else ('different' if exitcode in (0,2) else 'incomplete')
   cnt[verdict]+=1
   cnt[row['set'],verdict]+=1
   fo.write('\t'.join(map(str,(n,o,row['set'],verdict,w['exit'],exitcode,len(expected),len(out),w['sha256'],sha(out))))+'\n')
   if verdict!='match':
    al=out.splitlines();el=expected.splitlines()
    ix=next((i for i,(a,e) in enumerate(zip(al,el)) if a!=e),min(len(al),len(el)))
    def line(ls):
     if ix>=len(ls):return None
     try:return json.loads(ls[ix])
     except ValueError:return ls[ix].decode(errors='replace')[:1000]
    priv.write(json.dumps(dict(name=n,observer=o,verdict=verdict,index=ix,expected=line(el),actual=line(al),error=err.decode(errors='replace')[:1000]))+'\n')
print(dict(cnt))
