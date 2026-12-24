import json,pathlib,sys,hashlib
from generate657 import D,start
from finder import check
W=pathlib.Path(sys.argv[2]);(W/'starts').mkdir(parents=True,exist_ok=True);rows=[]
b=[[4,4,10],[4,0,6],[-4,0,0],[0,-4,0]];r=[0,0,0,0];p=b+[[-6,-4,-13]];s=r+[1]
for name,B,rels,t,w,d,e in [('reader-point',b,r,1,[3,2],2,1),('reader-wrong-point',b,r,1,[4,2],2,0),('reader-proof',p,s,2,[2,1,0,0,2],1,2),('reader-wrong-proof',p,s,2,[2,1,0,0,1],1,0)]:
 assert check(2,B,4,rels,t,w,d)==e;doc=start(name,2,B,4,rels,t,w,d);raw=(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n').encode();(W/'starts'/f'{name}.json').write_bytes(raw);rows.append(dict(name=name,n=2,m=len(B),B=B,D=4,relations=rels,tag=t,w=w,d=d,group='reader',expected=str(e),start_sha=hashlib.sha256(raw).hexdigest(),observers=['ordinary']))
(W/'PLAN.json').write_text(json.dumps(rows));(D/'PLAN-reader.json').write_text(json.dumps(rows,indent=2)+'\n')
