import json,sys,pathlib,hashlib
from linear_gen import D,start,signed
from finder import validate
W=pathlib.Path(sys.argv[2]);(W/'starts').mkdir(parents=True,exist_ok=True)
p=json.loads((D/'checker-I.json').read_text());rows=[]
for name,B,t,w,d,expected in [('reader-yes',[[8,6,10],[4,-3,1]],1,[9,8],12,1),('reader-no',[[6,-8,2],[9,-12,6]],2,[-3,2],1,2),('reader-yes-wrong',[[8,6,10],[4,-3,1]],1,[8,8],12,0),('reader-no-wrong',[[6,-8,2],[9,-12,6]],2,[0,0],1,0)]:
 assert validate(2,B,t,w,d)==expected
 data=('tuple',2,('tuple',*(('tuple',*(signed(x) for x in r))for r in B)),12,t,('tuple',*(signed(x) for x in w)),d)
 doc=start(p,name,data);doc['grant']={'W':10**8,'C':10**7};raw=(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n').encode();(W/'starts'/f'{name}.json').write_bytes(raw)
 rows.append(dict(name=name,B=B,D=12,n=2,m=2,tag=t,w=w,d=d,group='reader',expected=str(expected),observers=['ordinary'],start_sha=hashlib.sha256(raw).hexdigest()))
(W/'PLAN.json').write_text(json.dumps(rows,indent=2)+'\n');(D/'PLAN-reader.json').write_text(json.dumps(rows,indent=2)+'\n')
