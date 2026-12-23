from rewrite import *
from model import *
import hashlib,base64,gzip,tarfile,io
def sha(b):return hashlib.sha256(b).hexdigest()
def start(doc,v,key,grant=(1000000,1000000)):
 x=copy.deepcopy(doc);pool=x['pool'];counts=dict(x['declarations']);counts.update(order=3,truth=2,option=2)
 def store(v):
  if type(v)==int:r=v
  elif isinstance(v,Case):r=['case',v.name,counts[v.name],v.j,store(v.p)]
  else:r=['tuple',[store(a) for a in v]]
  for k,a in pool.items():
   if a==r:return k
  k='q'+str(len(pool));assert k not in pool;pool[k]=r;return k
 lab=store(v);e=x['program']['entry']
 x.update(batch='D0382',start=key,context={'admission':'0382','admission_map':'map','build':'linux-dot','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'rules-study','schedule':'no-external-interruption','scope':'serial-root'},admissions={'input':lab},offered=['input'],grant={'W':grant[0],'C':grant[1]},selection=[e,'entry',1])
 return x
def prune(doc,entry):
 d=copy.deepcopy(doc);p=d['program'];defs=p['definitions'];seen=set()
 def visit(k):
  if k in seen:return
  seen.add(k)
  for n in defs[k]['sites'].values():
   if n[0]=='call':visit(n[1])
 visit(entry);p['definitions']={k:d for k,d in defs.items() if k in seen};p['entry']=entry
 return d
def library_wrapper(doc,op):
 d=copy.deepcopy(doc);p=d['program'];n=len(p['definitions'][op]['parameters'])
 p['definitions']['main']={'parameters':['input'],'root':'root','sites':{'root':['call',op,[f'g{i}' for i in range(n)]]}}
 s=p['definitions']['main']['sites']
 for i in range(n):
  s[f'g{i}']=['get',f'p{i}',f'i{i}'];s[f'p{i}']=['local','main.input'];s[f'i{i}']=['literal',['zero','one','two','three','four','five','six'][i]]
 return prune(d,'main')
def gallery():
 D=folder('0371');m=load(D/'SAMPLE-ARCHIVE.json')
 parts=sorted(D.glob('SAMPLE-RECORDS-*.tar.gz.b64'));z=b''.join(base64.b64decode(p.read_bytes()) for p in parts);assert sha(z)==m['compressed_sha256'];raw=gzip.decompress(z);assert sha(raw)==m['tar_sha256']
 with tarfile.open(fileobj=io.BytesIO(raw)) as t:
  for x in m['members']:
   a=t.extractfile(x['path']).read();assert sha(a)==x['sha256'] and len(a)==x['bytes']
   if x['path'].endswith('.start.json'):
    s=json.loads(a);p=s['program']['entry']
    for k in ('prime','pell','shortest'):
     q=load(D/'templates'/f'{k}.json')
     if q['program']==s['program']:yield k,x['path'],s
def modelstart(s):
 m=Meter(s)
 try:v=show(m.result(s['program']['entry'],[m.val(s['admissions']['input'])]));err=None
 except (Cap,RecursionError,Unmatched) as e:v=None;err=type(e).__name__
 return v,m.price(),err,m.fallback
