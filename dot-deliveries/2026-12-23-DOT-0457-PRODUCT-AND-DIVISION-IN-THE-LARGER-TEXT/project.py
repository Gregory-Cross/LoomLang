import pathlib,json,lzma,base64,sys,hashlib
from collections import Counter
p=pathlib.Path(sys.argv[1])
a=json.loads(lzma.decompress(base64.b64decode(p.read_bytes())))
starts={x['start']:x for x in a['starts']}
assert len(starts)==2000 and len(a['records'])==8000
counts=Counter()
with open('project.tsv','w') as ix,open('expected.jsonl','w') as ex:
 for r in a['records']:
  if (r['policy'],r['observer'])!=('R+1','ordinary'):continue
  if not r['records']:counts['not-run:empty-record']+=1;continue
  start=r['records'][0]['start']
  if not start.startswith('grid-'):counts['not-run:'+start.split('-')[0]]+=1;continue
  _,op,x,y=start.split('-'); x,y=int(x),int(y)
  e=next(e for e in r['records'] if e.get('event')==op)
  f=next(f for f in e['fragments'] if f['phase']=='Commit')
  pub=f['publication']
  forms=[v['reference'][1] for v in pub.get('natural_stages',[])]+[pub['reference'][1]]
  if op=='divmod':
   result=str(x//y)+','+str(x%y) if y else '0,'+str(x)
  else:result=str(pub['natural'])
  print(op,'N',x,'N',y,1,*e['balances_before'],'normal',file=ix)
  print(json.dumps(dict(start=start,W=f['debit'][0],C=f['debit'][1],settled=e['settled'],next=1+len(forms),forms=forms,result=result)),file=ex)
  counts['grid']+=1
print(dict(counts))
