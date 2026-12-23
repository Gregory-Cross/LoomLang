"""Collect the witnesses into EXTRA-REJECTS.json (author's input form) and check them: truth of claim, my validity, the author's own validator."""
from common import *;from indep import *;from t5_concrete import valid;from t7_witness import back,false_claim
def pack(x):
    if isinstance(x,C):return {'case':[x[0],x[1],pack(x[2])]}
    return [pack(a) for a in x] if isinstance(x,tuple) else x
R=json.load(open(WORK+'/witness.json'));rows={}
v=kcert(5,list(P5),1,range(5),P5);c=v[3]
manual={('nonplan','s035'):v[:3]+((c[0]+(0,),c[1],c[2]),),('nonplan','s041'):v[:3]+((c[0],c[1]+(0,),c[2]),)}
u=kcert(7,[(0,5),(5,1)]+list(P5)[1:],1,range(5),((0,5,1),)+P5[1:]);manual['ownerInverse','s048']=u[:3]+((u[3][0],u[3][1],u[3][2][:6]+((2,1),)),) # a spare vertex claims the place of the interior vertex 5
cnt=dict(false=0,invalid=0,none=0);red=[]
for r in R:
    f=r['false_claim'];t=f or r['invalid'];w=back(t,0) if t else manual.get((r['d'],r['s']))
    if w is None: cnt['none']+=1;red.append(f"{r['d']} {r['s']} {r['test']}");continue
    cnt['false' if f else 'invalid']+=1
    assert not valid(w) and (not f or false_claim(w) is True)
    q=rows.setdefault(tx(w),dict(claim_is_false=bool(f),input=pack(w),lost_checks=[]));q['lost_checks'].append(f"{r['d']}/{r['s']}/{'yes' if r['arm'] else 'no'}: {r['test']}")
L=sorted(rows.values(),key=lambda q:(not q['claim_is_false'],len(json.dumps(q['input']))))
e=Eng();
for i,q in enumerate(L):
    q['key']='extra-%02d'%i; assert not ok(e.run(J(q['input'])))
sys.path.insert(0,AUTH);import fixtures as fx
print(cnt,'distinct inputs',len(L),'false claims',sum(q['claim_is_false'] for q in L))
print('author validator says',__import__('collections').Counter(fx.independent(fx.unpack(q['input'])) for q in L),[q['key'] for q in L if fx.independent(fx.unpack(q['input']))!='refused'])
json.dump(red,open(WORK+'/redundant.json','w'),indent=0)
open(WORK+'/EXTRA-REJECTS.json','w').write('[\n'+',\n'.join(json.dumps(dict(key=q['key'],expected='refused',claim_is_false=q['claim_is_false'],lost_checks=q['lost_checks'],input=q['input']),separators=(',',':')) for q in L)+'\n]\n')
for q in L[:14]:print(q['key'],q['lost_checks'],json.dumps(q['input'],separators=(',',':'))[:700])
