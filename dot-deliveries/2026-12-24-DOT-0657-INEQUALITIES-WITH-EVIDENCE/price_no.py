import json,pathlib,sys,hashlib
from generate657 import D,start
from finder import check
W=pathlib.Path(sys.argv[2]);R=[]
for s in json.loads((D/'PLAN-price.json').read_text()):
 n=s['n'];B=s['B']+[[-a for a in s['B'][0][:-1]]+[-s['B'][0][-1]-1]];rels=s['relations']+[0];w=[1]+[0]*(len(B)-2)+[1];d=1;assert check(n,B,1,rels,2,w,d)==2;name='price-no-'+str(n);doc=start(name,n,B,1,rels,2,w,d);raw=(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n').encode();(W/'starts'/f'{name}.json').write_bytes(raw);R.append(dict(name=name,n=n,m=len(B),B=B,D=1,relations=rels,tag=2,w=w,d=d,group='priceNo',expected='2',start_sha=hashlib.sha256(raw).hexdigest(),observers=['ordinary']))
(D/'PLAN-priceNo.json').write_text(json.dumps(R,indent=2)+'\n');(W/'PLAN.json').write_text(json.dumps(R))
