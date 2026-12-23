"""Independent historical evaluator diagnostic comparison; no evaluator run."""
import base64,gzip,hashlib,json,pathlib,re,sys
from collections import Counter
p=pathlib.Path(sys.argv[1]);old,new=[{x['id']:x for x in map(json.loads,pathlib.Path(q).read_text().splitlines())} for q in sys.argv[2:]]
def sha(b):return hashlib.sha256(b).hexdigest()
history={}
for archive in json.loads((p/'ARCHIVES.json').read_text()):
 comp=base64.b64decode(''.join((p/x).read_text() for x in archive['chunks']));assert sha(comp)==archive['gzip_sha256']
 raw=gzip.decompress(comp);assert sha(raw)==archive['sha256'] and len(raw)==archive['bytes']
 for x in map(json.loads,raw.splitlines()):
  if 'input_sha256' in x:history[x['id'],x['observer'],x['input_sha256']]=x
counts=Counter();pairs=Counter();out=[]
for k,x in new.items():
 for obs in ('ordinary','linked-exact'):
  z=history.get((k,obs,x['input_sha256']))
  if not z:counts['id+sha+observer missing']+=1;continue
  counts['id+sha+observer matched']+=1
  a=x['prepare-'+obs];o=old[k]['prepare-'+obs]
  if z['status']!='TOOL' or a['status']=='OK':continue
  counts['both refusal']+=1
  pairs[(a['status'],a.get('reason',''),z['stderr'].strip())]+=1
  if a.get('reason','').startswith('Prepare '):
   loc=a['reason'].split(':',1)[0].removeprefix('Prepare ')
   loc='<document>' if loc.startswith('document root') else loc
   m=re.search(r' at (/(?:[^\n]*)|<document>)$',z['stderr'].strip())
   if m:
    cls='same explicit pointer' if loc==m[1] else 'different explicit pointer'
   else:cls='evaluator no comparable explicit pointer'
   counts[cls]+=1
   out.append(dict(id=k,observer=obs,sha=x['input_sha256'],writer=a['reason'],evaluator=z['stderr'].strip(),classification=cls))
  else:counts['writer not new explicit pointer']+=1
print('COUNTS',json.dumps(counts,sort_keys=True))
for x in out:
 if x['classification']=='different explicit pointer':print(json.dumps(x,ensure_ascii=False,separators=(',',':')))
print('EXACT MESSAGE PAIRS')
for (a,b,c),n in pairs.most_common():print(json.dumps(dict(n=n,writer_status=a,writer_reason=b,evaluator=c),ensure_ascii=False,separators=(',',':')))
