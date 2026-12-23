"""Reconstruct only exact full postimages contained in the sealed second.patch; no Git access."""
from pathlib import Path
import json,hashlib,zlib,gzip,re
P=Path(__file__).resolve().parent
f=P.parent/'inputs/cloud-deliveries/2026-12-23-repaired-set-review/patch/second.patch'
sha=lambda b:hashlib.sha256(b).hexdigest()
blob=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
ALPH=b'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&()*+-;<=>?@^_`{|}~';assert len(ALPH)==85;digit={x:i for i,x in enumerate(ALPH)}
sections={s.split(b'\n',1)[0].rsplit(b'/set/',1)[1].decode():s for s in f.read_bytes().split(b'\ndiff --git ') if b'/set/' in s.split(b'\n',1)[0]}

def postimage(sec,start,new_count):
 ln=sec.splitlines();i=next(i for i,x in enumerate(ln) if x.startswith(start));out=[]
 for x in ln[i+1:]:
  if not x or x.startswith(b'@@'):break
  assert x[0] in b' +-',x
  if x[0]!=45:out.append(x[1:])
 assert len(out)==new_count,(len(out),new_count)
 return b'\n'.join(out)+b'\n'
setraw=postimage(sections['set.json'],b'@@ -1,53 +1,60 @@',60);assert sha(setraw)=='00a005aed1074574402c33cea5d996b0924fb840af548905d5748731014018bc';(P/'RECONSTRUCTED-SET.json').write_bytes(setraw);top=json.loads(setraw)
# Entire seal source hunk, hash-check to see whether any tail beyond hunk is absent.
s=postimage(sections['seal.py'],b'@@ -1,51 +1,132 @@',132);(P/'seal-hunk.txt').write_bytes(s);print('seal hunk length',len(s),'sha256',sha(s),'full seal matches',sha(s)==top['tools']['seal.py'])
B=P.parent/'reconstructed';B.mkdir(exist_ok=False);out={}
for rule in ('decided','today'):
 name='records-'+rule+'.jsonl.gz';sec=sections[name];i=sec.index(b'GIT binary patch\n')+len(b'GIT binary patch\n');h,rest=sec[i:].split(b'\n',1);kind,sz=h.split();assert kind==b'literal';z=b''
 for line in rest.splitlines():
  if not line:break
  n=(line[0]-64 if line[0]<=90 else line[0]-70);assert 1<=n<=52 and len(line[1:])==5*((n+3)//4)
  a=[]
  for j in range(1,len(line),5):
   t=0
   for c in line[j:j+5]:t=t*85+digit[c]
   a.append(t.to_bytes(4,'big'))
  z+=b''.join(a)[:n]
 raw=zlib.decompress(z);assert len(raw)==int(sz) and sha(raw)==top['files'][name];gitsha=re.search(rb'^index [0-9a-f]+\.\.([0-9a-f]+) ',sec,re.M)[1].decode();assert blob(raw)==gitsha
 b=gzip.decompress(raw);(B/name).write_bytes(raw);(B/name[:-3]).write_bytes(b);rows=list(map(json.loads,b.splitlines()));out[rule]=dict(bytes=len(raw),sha256=sha(raw),git_blob=gitsha,decompressed_bytes=len(b),records=len(rows));print(rule,out[rule], 'row fields', list(rows[0]),'types',[(k,type(v).__name__) for k,v in rows[0].items()]);print('first values',[(k,str(v)[:50]) for k,v in rows[0].items()])
(P/'RECONSTRUCTION.json').write_text(json.dumps({'set_sha256':sha(setraw),'seal_hunk_sha256':sha(s),'seal_full_hash_match':sha(s)==top['tools']['seal.py'],'records':out},indent=2)+'\n')
# expected rows only added complete entries matching 22 new document slugs
D={r['name'][:-5]:r for r in json.loads((P/'DOCS-RECONSTRUCTED.json').read_text())};expected={}
for x in sections['expected.jsonl'].splitlines():
 if x.startswith(b'+{'):
  r=json.loads(x[1:]);
  if r['name'] in D:assert r['document']==D[r['name']]['sha256'];expected[r['name']]=r
assert set(expected)==set(D);(P/'EXPECTED-22.json').write_text(json.dumps(expected,indent=2,ensure_ascii=False)+'\n')
