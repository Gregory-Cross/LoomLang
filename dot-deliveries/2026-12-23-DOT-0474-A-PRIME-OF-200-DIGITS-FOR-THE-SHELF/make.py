"""Generate resolved a4-pair candidate starts. No installation or other source dependencies."""
import json,sys,pathlib,copy,argparse
import pratt
D=pathlib.Path(__file__).resolve().parent
def build(target,rows,name,before=False):
 t=json.loads((D/('program-before.json' if before else 'program.json')).read_text())
 pool={};intern={}
 def add(v):
  v=tuple(v) if isinstance(v,list) else v
  if isinstance(v,tuple):
   refs=tuple(add(x) for x in v);key=('t',refs);desc=['tuple',list(refs)]
  else:
   assert isinstance(v,int) and v>=0;key=('n',v);desc=v
  if key not in intern:
   ref='v'+str(len(intern));intern[key]=ref;pool[ref]=desc
  return intern[key]
 # Builtin unit and cases must be distinct values and have canonical arities.
 unit=add(())
 for kind,n in [('option',2),('order',3)]:
  for i in range(n):pool['builtin_'+kind+str(i)]=['case',kind,n,i,unit]
 for defn in t['program']['definitions'].values():
  for s in defn['sites'].values():
   if s[0]=='literal':s[1]=add(s[1])
 t['admissions']={'input':add((target,tuple(tuple(r) for r in rows)))}
 t['pool']=pool;t['batch']='DOT0474';t['start']=name;t['context']['program']=name
 return t
def encode(doc):return json.dumps(doc,separators=(',',':'),sort_keys=True).encode()
def bounded_factor(n,budget=1000000):
 assert n>0
 r=[];d=2;steps=0
 while d*d<=n:
  if steps>=budget:raise ValueError('neighbour not factored within trial budget')
  steps+=1
  while n%d==0:r.append(d);n//=d
  d=3 if d==2 else d+2
 if n>1:r.append(n)
 return r
def make_checked(n):
 if n<2:raise ValueError('target below two')
 found={}
 def visit(p):
  if p==2 or p in found:return
  fs=bounded_factor(p-1)
  for q in set(fs):visit(q)
  w=pratt.witness(p,fs,10000)
  if w is None:raise ValueError('no full order witness found within budget; no primality assertion')
  found[p]=(w,fs)
 visit(n);ids={p:i for i,p in enumerate([2]+sorted(found))}
 rows=[(p,found[p][0],tuple(sorted(ids[q] for q in found[p][1]))) for p in sorted(found)]
 if pratt.verify(rows,n)!=(0,n):raise ValueError('certificate rejected locally')
 return rows
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('target',type=int);a.add_argument('--certificate',type=pathlib.Path);a.add_argument('--write',type=pathlib.Path);opts=a.parse_args()
 try:
  rows=json.loads(opts.certificate.read_text()) if opts.certificate else make_checked(opts.target)
  if isinstance(rows,dict): assert rows['target']==opts.target;rows=rows['rows']
  result=pratt.verify(rows,opts.target)
  if result[0]!=0:print('SUBMITTED CERTIFICATE REJECTED',pratt.REASON[result[0]],result[1])
  else:print('HOST CERTIFICATE CHECK: PRIME',opts.target)
  if opts.write: opts.write.write_bytes(encode(build(opts.target,rows,'prime-'+str(opts.target))))
 except (ValueError,AssertionError) as e:print('NO CERTIFICATE PRODUCED:',e);sys.exit(2)
