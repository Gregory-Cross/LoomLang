import json,hashlib,sys,pathlib,copy
from formulas import body,plus,U
Q=pathlib.Path(sys.argv[1]);W=pathlib.Path(sys.argv[2]);P=next((Q/'inputs/dot-deliveries').glob('*0641*'));sys.path.insert(0,str(P))
from generate import start,signed
D=pathlib.Path(__file__).parent;lib=json.loads((P/'library.json').read_text())
rows=[]
def add(name,op,x,y,data,p,price,expected):
 d=start(p,name,data);d['grant']={'W':price[0],'C':price[1]}
 raw=(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode()
 (W/'starts'/(name+'.json')).write_bytes(raw)
 rows.append(dict(name=name,op=op,x=x,y=y,group='extra',expected=expected,price=price,start_sha=hashlib.sha256(raw).hexdigest(),observers=['ordinary']))
for op,x,y,expect in [('subtract',-8,3,'signed.1(11)'),('dividePositive',-8,3,'⟨signed.1(3),1⟩')]:
 p=copy.deepcopy(lib);p['program']['entry']='client';p['program']['definitions']['client']={'parameters':['x'],'root':'s0','sites':{'s0':['call',op,['s1','s4']],'s1':['get','s2','s3'],'s2':['local','client.x'],'s3':['literal','v0'],'s4':['get','s5','s6'],'s5':['local','client.x'],'s6':['literal','v4']}}
 v=y if op=='dividePositive'else signed(y);data=('tuple',signed(x),v)
 add('reader-'+op,op,x,y,data,p,plus(body(op,x,y),U(12)),expect)
p=copy.deepcopy(lib)
for name,callee in [('user_wrap','fromNat'),('user_main','user_wrap')]:
 p['program']['definitions'][name]={'parameters':['x'],'root':'s0','sites':{'s0':['call',callee,['s1']],'s1':['local',name+'.x']}}
p['program']['entry']='user_main'
for n in (0,42):add('client-'+str(n),'client',n,0,n,p,plus(body('fromNat',n),U(5)),f'signed.0({n})')
(D/'CLIENT-PROGRAM.json').write_text(json.dumps(p,ensure_ascii=False,separators=(',',':'))+'\n')
(D/'EXTRA-PANEL.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
(W/'PLAN.json').write_text(json.dumps(rows))
