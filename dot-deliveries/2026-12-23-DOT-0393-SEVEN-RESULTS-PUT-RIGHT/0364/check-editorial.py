"""Standalone editorial checks. No HTTP, no evaluator."""
import json, pathlib, re, hashlib, copy
root=pathlib.Path(__file__).resolve().parent
def digest(b): return hashlib.sha256(b).hexdigest()
def load():
 return {p:(root/p).read_bytes() for p in ['NEIGHBOURS.md','NEIGHBOURS-LONG.md','SOURCES.md','STATUS.json','AUDIT-BINDINGS.json']}
def links(s):
 refs=dict(re.findall(r'^\[([^]]+)\]: (https://\S+)$',s,re.M))
 uses=re.findall(r'\[[^]\n]+\]\[([^]\n]+)\]',s)
 assert set(uses)==set(refs),(set(uses)-set(refs),set(refs)-set(uses))
 return len(refs),len(uses)
def longpage(s):
 n=len(s.splitlines()); assert n<=70,n
 assert len(re.findall(r'^## [1-7]\. .+',s,re.M))==7
 return n,links(s)
def check(b,disable=None):
 short=b['NEIGHBOURS.md'].decode(); long=b['NEIGHBOURS-LONG.md'].decode()
 assert longpage(long)[0]<=70
 assert len(re.findall(r'^\| \*\*(?:Lean|LRAT|Wasmtime|Ethereum|RAML|JCS|CakeML)\*\*',short,re.M))==7
 links(short)
 a=json.loads(b['AUDIT-BINDINGS.json']); st=json.loads(b['STATUS.json'])
 if disable!='audit':
  assert set(a)=={'NEIGHBOURS.md','NEIGHBOURS-LONG.md','SOURCES.md','STATUS.json'}
  for p,h in a.items(): assert digest(b[p])==h,('audit',p)
 if disable!='status':
  assert st['eip3155']['deadline']=='2025-03-01' and st['eip3155']['status']=='Last Call'
  assert st['wasmtime']['version']=='53.0.0-dev'
  for k in ('eip3155','wasmtime'): assert st[k]['access']=='2026-12-23'
 if disable!='papers':
  for k,v in [('raml17','arXiv:1611.00692v1'),('cakespace','10.1145/3428272')]:
   assert st[k]['version']==v and st[k]['mode']=='PDF opened' and st[k]['access']=='2026-12-23'
   assert st[k]['sections']
  assert 'safe_for_space at read_limits' in st['cakespace']['conditions']
  for page in (short,long):
   assert 'https://cakeml.org/oopsla20.pdf' in page and 'https://arxiv.org/pdf/1611.00692v1' in page
 return True
def mutate(b,name):
 b=copy.deepcopy(b)
 if name=='audit':
  a=json.loads(b['AUDIT-BINDINGS.json'])
  a['NEIGHBOURS.md']='0'*64
  b['AUDIT-BINDINGS.json']=json.dumps(a).encode()
 else:
  # simulate a freshly sealed but semantically incomplete source ledger.
  s=json.loads(b['STATUS.json'])
  if name=='status': del s['eip3155']['deadline']
  elif name=='papers': s['cakespace']['conditions'].remove('safe_for_space at read_limits')
  b['STATUS.json']=json.dumps(s).encode()
  a=json.loads(b['AUDIT-BINDINGS.json']);a['STATUS.json']=digest(b['STATUS.json'])
  b['AUDIT-BINDINGS.json']=json.dumps(a).encode()
 return b
if __name__=='__main__':
 manifest=json.loads((root/'BOUND-0364.json').read_text())
 for row in manifest:
  path=row['path']
  if 'DOT-0364-' in path:
   file=root/'history/original-0364'/path.split('DOT-0364-OUR-NEIGHBOURS-ON-ONE-PAGE/',1)[1]
  else: file=root/'history'/path.rsplit('/',1)[-1]
  b=file.read_bytes()
  assert len(b)==row['bytes'] and digest(b)==row['sha256'],path
 print(len(manifest),'current input size/digest matches (archived copies)')
 old=root/'history/original-0364'
 print('original structural checks',longpage((old/'NEIGHBOURS.md').read_text()))
 for p in ['READER-PROGRAMMER.md','READER-SCEPTIC.md','NEIGHBOURS-DRAFT.md']:
  print(p,digest((old/p).read_bytes()))
 b=load();assert check(b)
 print('new long',longpage(b['NEIGHBOURS-LONG.md'].decode()),'new short',links(b['NEIGHBOURS.md'].decode()))
 for g in ['audit','status','papers']:
  m=mutate(b,g)
  try: check(m)
  except (AssertionError,KeyError): print(g,'rejected corruption')
  else: raise AssertionError('missed '+g)
  assert check(m,disable=g)
  print(g,'removed guard permits corruption (mutation sensitivity)')
 print('all editorial checks passed')
