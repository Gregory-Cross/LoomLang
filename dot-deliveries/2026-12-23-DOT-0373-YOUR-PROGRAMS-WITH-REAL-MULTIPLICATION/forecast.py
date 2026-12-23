"""Original 40 starts, preserve no-mul families untouched; comparative model exact where available."""
from panel_r1 import folder,read,lines,checker_cases,load_checkers,result
from model import Model
from rewrites import simple
from rewrites_r1 import rewrite
import copy,json
def only_mul(doc,k):
 x=copy.deepcopy(doc);n='mul' if k in ('pell','prime') else 'nmul';d=x['program']['definitions']
 if n in d:d[n]=simple(n,d[n]['parameters'],'mul')
 return x
docs=load_checkers();cases={(k,key):inp for k,key,inp,_,_ in checker_cases()}
old40=lines(folder('0365'),'REWRITE-CASES.jsonl')
for r in old40:
 c=r['card'];key=r['key'];old=r['price'];forecast=r['hypothetical'];kind=None
 if c=='0353':kind='pell'
 if c=='0354':kind='ob' if key.startswith('OB') else 'snf'
 if c=='0360':kind='poly'
 if kind:
  doc=docs[kind];inp=cases[kind,key]
 elif c=='0361':
  doc=read(folder('0361'),key+'-START.json');inp=Model(doc).values[doc['admissions']['input']];kind='library'
 else:
  assert r['multiplications']==0
  print(json.dumps(dict(card=c,key=key,old=old,forecast_inline=forecast,replayed=False,reason='no affected operations in source-bound historical multiply summary; unchanged multiplication-only control; unbound exact original graph',mul_only=old,full=None)),flush=True);continue
 a=result(doc,inp);b=result(only_mul(doc,kind),inp);z=result(rewrite(doc,kind)[0],inp)
 print(json.dumps(dict(card=c,key=key,old=old,forecast_inline=forecast,replayed=True,old_model=a['cost'],old_agrees=a['cost']==old,mul_only=b['cost'],full=z['cost'],same_answer=a.get('value')==b.get('value')==z.get('value'),multiply_calls=r['multiplications'],wrapper_delta=b['cost'][0]-forecast[0])),flush=True)
