import base64,gzip,hashlib,json,pathlib,sys
from collections import Counter,defaultdict
p=pathlib.Path(sys.argv[1]);old=pathlib.Path(sys.argv[2]);new=pathlib.Path(sys.argv[3])
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):return {x['id']:x for x in map(json.loads,p.read_text().splitlines())}
a,b=load(old),load(new);assert a.keys()==b.keys()
stats=Counter();groups=Counter();changed=[];by_reason=Counter();history={}
for row in json.loads((p/'ARCHIVES.json').read_text()):
 comp=base64.b64decode(''.join((p/x).read_text() for x in row['chunks']));assert sha(comp)==row['gzip_sha256']
 raw=gzip.decompress(comp);assert sha(raw)==row['sha256'] and len(raw)==row['bytes']
 for x in map(json.loads,raw.splitlines()):
  if 'input_sha256' in x:
   history[x['input_sha256'],x['observer']]=x
for k,x in a.items():
 y=b[k]
 if 'generation_error' in x:assert x==y;stats['generation_error']+=1;continue
 assert x['input_sha256']==y['input_sha256']
 for key in ('prepare-ordinary','prepare-linked-exact','emit-production','emit-development'):
  oldr,newr=x[key],y[key];lane=key.split('-')[0];stats[lane+' total']+=1
  norm=lambda r:{k:v for k,v in r.items() if k not in ('place','function')}
  same=norm(oldr)==norm(newr)
  if oldr['status']=='OK':stats[lane+' old OK']+=1;assert same,(k,key,oldr,newr)
  if not same:
   assert lane=='prepare' and oldr['status'] in ('KeyError','TypeError','AttributeError','IndexError') and newr['status']=='ValueError',(k,key,oldr,newr)
   stats['converted']+=1;changed.append((x,key,oldr,newr))
  if oldr['status'] in ('KeyError','TypeError','AttributeError','IndexError'):
   stats[lane+' old exception']+=1
   groups[(lane,oldr['status'],oldr['place'],oldr['function'], 'converted' if not same else 'unchanged')]+=1
  if lane=='prepare':
   z=history.get((x['input_sha256'],key.split('-',1)[1]))
   if z:
    stats['history matched']+=1
    if z['status']=='TOOL' and newr['status']!='OK':
     stats['both tool/refusal']+=1
     if not same:
      by_reason[(newr['reason'],z['stderr'].strip())]+=1
print('COUNTS',json.dumps(stats,sort_keys=True))
print('GROUPS')
for g,n in sorted(groups.items()):print(n,*g,sep='\t')
print('REASON PAIRS (changed prepare and historical evaluator tool only)')
for g,n in by_reason.most_common():print(n,*g,sep='\t')
for x,key,o,n in changed:
 if key=='prepare-ordinary':
  print('CASE',x['id'],x['path'],x['op'],o['status'],repr(o['reason']),n['reason'],sep='\t')
