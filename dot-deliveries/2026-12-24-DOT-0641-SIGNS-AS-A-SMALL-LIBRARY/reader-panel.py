from generate import *
import json,hashlib,sys
from pathlib import Path
w=Path(sys.argv[1]);r=w/'reader';r.mkdir();(r/'starts').mkdir()
body=L('d',C('subtract',C('fromNat',P('mul',N(2),V('n'))),C('fromNat',P('mul',N(5),N(3)))),T(V('d'),C('dividePositive',V('d'),N(4))))
p=graph([('main',['n'],body)]+LIB)
(r/'program.json').write_text(json.dumps(p,separators=(',',':'))+'\n')
plans=[]
for n,expected in [(1,'⟨signed.1(13),⟨signed.1(4),3⟩⟩'),(8,'⟨signed.0(1),⟨signed.0(0),1⟩⟩')]:
 name='reader-'+str(n);b=(json.dumps(start(p,name,n),separators=(',',':'))+'\n').encode();(r/'starts'/(name+'.json')).write_bytes(b)
 plans.append(dict(name=name,op='reader-det-div',x=n,y=4,arm='signed-reader',group='reader',width=None,parent=None,expected=expected,start_sha=hashlib.sha256(b).hexdigest(),start_bytes=len(b),observers=['ordinary','linked-exact']))
(r/'PLAN.json').write_text(json.dumps(plans,separators=(',',':'))+'\n')
