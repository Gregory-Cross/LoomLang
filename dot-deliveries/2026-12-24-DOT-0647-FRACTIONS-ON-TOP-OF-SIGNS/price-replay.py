import pathlib,sys,json,hashlib,copy
from fractions import Fraction as F
from fraction_gen import Q,D,start,signed,build,V,N,C,L,G,T
from fraccost import wholeprice,body,plus,U
W=pathlib.Path(sys.argv[2]);rows=[]
def add(name,p,d,expect,price,x=None,y=None,op=None):
 d['start']=name;d['grant']={'W':price[0],'C':price[1]}
 raw=(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode()
 (W/'starts'/(name+'.json')).write_bytes(raw)
 rows.append(dict(name=name,op=op,x=str(x),y=str(y),group='price-replay',expected=expect,price=price,start_sha=hashlib.sha256(raw).hexdigest(),observers=['ordinary']))
for r in json.loads((D/'PLAN-hand.json').read_text()):
 d=json.loads((W/'starts'/(r['name']+'.json')).read_text());x,y=F(r['x']),F(r['y'])
 add('exact-'+r['name'],None,d,r['expected'],wholeprice(r['op'],x,y),x,y,r['op'])
def frac(f):return ('tuple',signed(f.numerator),f.denominator)
x=V('x');z=V('z')
# Reader compound question, add then subtract, with third get index=2 (two-bit).
p=build([('main',['x'],L('z',C('fracAdd',G(x,0),G(x,1)),C('fracSub',z,G(x,2))))],'main')
a,b,c=F(1,2),F(1,3),F(5,6)
price=plus(U(20),body('fracAdd',a,b),body('fracSub',a+b,c))
d=start(p,'reader-composed',('tuple',frac(a),frac(b),frac(c)))
add('reader-composed',p,d,'⟨signed.0(0),1⟩',price,a,b,'compose')
(D/'reader-compose.json').write_text(json.dumps(p,ensure_ascii=False,separators=(',',':'))+'\n')
p=json.loads((D/'program-fracDiv.json').read_text());a,b=F(-2,3),F(4,9)
d=start(p,'reader-div',('tuple',frac(a),frac(b)))
add('reader-div',p,d,'option.1(⟨signed.1(3),2⟩)',wholeprice('fracDiv',a,b),a,b,'fracDiv')
(D/'PLAN-price-replay.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n');(W/'PLAN.json').write_text(json.dumps(rows))
print(len(rows),'exact grant replay offers')
