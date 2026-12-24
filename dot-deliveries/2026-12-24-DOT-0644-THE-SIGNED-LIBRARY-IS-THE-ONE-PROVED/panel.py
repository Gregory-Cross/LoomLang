"""Construct exact starts by extending unchanged library prefix. One unary caller.
Predictions come from fixed formula and host integer result, not runtime output."""
import json,hashlib,sys,pathlib,copy
from formulas import body,plus,U
Q=pathlib.Path(sys.argv[1]);W=pathlib.Path(sys.argv[2]);P=next((Q/'inputs/dot-deliveries').glob('*0641*'));sys.path.insert(0,str(P))
from generate import start,signed
D=pathlib.Path(__file__).parent
lib=json.loads((P/'library.json').read_text());(W/'starts').mkdir(exist_ok=True)
cases={
'fromNat':[(0,0),(1024,0)],'negative':[(0,0),(1023,0)],'negate':[(0,0),(-7,0),(9,0)],'abs':[(-9,0),(0,0)],
'difference':[(1,7),(7,1),(3,3)],'add':[(2,4),(-2,-4),(7,-7),(-2,9)],
'subtract':[(6,9),(-4,-4),(-3,5)],'multiply':[(0,-4),(-5,-7),(-63,8)],
'compare':[(2,-3),(-7,2),(-7,-3),(3,3)],'dividePositive':[(7,3),(-7,3),(-6,3),(-1,4),(1,8)]}
unary={'fromNat','negative','negate','abs'}
def show(n):return f'signed.{0 if n>=0 else 1}({abs(n)})'
def result(op,x,y):
 if op=='compare':return f'order.{(x>y)+(x>=y)}(⟨⟩)'
 if op=='abs':return str(abs(x))
 if op=='dividePositive':q,r=divmod(x,y);return f'⟨{show(q)},{r}⟩'
 return show({'fromNat':lambda:x,'negative':lambda:-x,'negate':lambda:-x,'difference':lambda:x-y,'add':lambda:x+y,'subtract':lambda:x-y,'multiply':lambda:x*y}[op]())
def driver(op):
 p=copy.deepcopy(lib);name='client';sites={}
 if op in unary:
  sites={'s0':['call',op,['s1']],'s1':['local','client.x']}
 else:
  sites={'s0':['call',op,['s1','s4']],'s1':['get','s2','s3'],'s2':['local','client.x'],'s3':['literal','v0'],'s4':['get','s5','s6'],'s5':['local','client.x'],'s6':['literal','v4']}
 p['program']['definitions'][name]={'parameters':['x'],'root':'s0','sites':sites};p['program']['entry']=name
 return p
rows=[]
for op,vals in cases.items():
 p=driver(op)
 for i,(x,y) in enumerate(vals):
  z=x if op in ('fromNat','negative','difference')else signed(x)
  v=y if op in ('difference','dividePositive')else signed(y)
  data=z if op in unary else ('tuple',z,v)
  ident=op+'-'+str(i);d=start(p,ident,data)
  price=plus(body(op,x,y),U(3 if op in unary else 12))
  d['grant']={'W':price[0],'C':price[1]}
  raw=(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode()
  (W/'starts'/(ident+'.json')).write_bytes(raw)
  rows.append(dict(name=ident,op=op,x=x,y=y,group='panel',expected=result(op,x,y),price=price,body=body(op,x,y),start_sha=hashlib.sha256(raw).hexdigest(),observers=['ordinary']))
(D/'PANEL.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n');(W/'PLAN.json').write_text(json.dumps(rows))
print(len(rows),'starts')
