"""Supplement only: modify fields of the already-bound 132 reduced answers.
No evaluator is executed, no coherent alternative semantics is asserted.
Usage: python projection-sensitivity.py <bound checks directory>
"""
import sys, json, hashlib, copy, collections
from pathlib import Path
root=Path(sys.argv[1])
rawstarts=(root/'starts.jsonl').read_text().split('\n')[:-1];starts=[json.loads(l) for l in rawstarts]
expected=[json.loads(l) for l in (root/'expected.jsonl').read_text().split('\n')[:-1]]
assert len(starts)==len(expected)==132;assert [hashlib.sha256(l.encode()).hexdigest() for l in rawstarts]==[a['sha256'] for a in expected]
def namestr(x):return json.dumps(x,sort_keys=True,ensure_ascii=False)
def canonical(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def hasrun(x):return x.get('ordinary',{}).get('run',{})
def naturals(s,run):
 m={namestr(k):v for k,v in s.get('pool',{}).items() if isinstance(v,int)}
 m[namestr(['canonical','natural-zero'])]=0
 for e in run.get('events',[]):
  k=e.get('key',[])
  if k and k[0]=='natural':m[namestr(e['formed'])]=int(k[1])
 return m
def mutate(i,s,a):
 r=hasrun(a); ev=r.get('events',[]); end=r.get('end',{}); pool=naturals(s,r)
 for e in ev:
  row=e.get('row','');k=e.get('key',[]);ops=e.get('operands',[]);v=[pool.get(namestr(x)) for x in ops]
  # For the projected event's field only; downstream event consistency not enforced.
  if i==1 and row=='add.natural' and len(v)==2 and None not in v:k[1]=str(max(v[0]-v[1],0))
  if i==2 and row=='sub.natural' and len(v)==2 and None not in v:k[1]=str(abs(v[0]-v[1]))
  if i==3 and row=='compare.same-width' and len(v)==2 and v[0] is not None and v[0]==v[1]:k[3]=0
  if i==4 and row=='compare.different-width':k[3]=2-int(k[3])
  if i==7 and row=='length.tuple' and len(ops)==1:
   tup=next((z['key'][1] for z in ev if z.get('formed')==ops[0] and z.get('key',[None])[0]=='tuple'),None)
   if tup is None and isinstance(ops[0],str):
    val=s.get('pool',{}).get(ops[0]);tup=val[1] if isinstance(val,list) and val[0]=='tuple' else None
   if tup is not None:k[1]=str(len(set(map(namestr,tup))))
  if i in [8,9,10,11,12] and row=={8:'add.wrong-kind',9:'sub.wrong-kind',10:'compare.wrong-kind',11:'get.wrong-kind',12:'length.wrong-kind'}[i]:e['chose']=['canonical','natural-zero']
  if i==13 and row=='tuple.form':k[1]=[json.loads(x) for x in dict.fromkeys(map(namestr,k[1]))] if len({namestr(x) for x in k[1]})!=len(k[1]) else k[1]
  if i==14 and row=='case.form':k[-1]=['builtin','empty-tuple']
  if i==16 and row in ['add.natural','sub.natural','compare.same-width','compare.different-width']:e['operands']=ops[::-1]
  if i in [19,20,23] and row=={19:'literal.read',20:'local.read',23:'top.entry'}[i]:e['price'][0]=0
  if i==24 and row=='add.natural' and len(v)==2 and None not in v:e['price'][1]=max(max(x.bit_length(),1) for x in v)+1
  if i==25 and row=='sub.natural' and len(v)==2 and None not in v:e['price'][1]=max(v[0].bit_length(),1)
  if i==26 and row=='add.natural' and len(v)==2 and None not in v:
   widths=[max(x.bit_length(),1) for x in v];e['price'][0]-=4*(2*(sum(widths)+2)).bit_length()
  if i==27 and row=='compare.different-width' and len(v)==2 and None not in v:e['price'][0]+=2*max(max(x.bit_length(),1) for x in v)
  if i==28 and row=='compare.same-width' and len(v)==2 and None not in v:
   # First differing bit down from high bit. Full quoted scan remains required.
   m=max(max(x.bit_length(),1) for x in v);diff=v[0]^v[1]
   if diff:e['price'][0]-=2*(diff.bit_length()-1)
  if i==32 and 'formed' in e:
   if k and k[0]=='natural':
    eq=next((nm for nm,vv in pool.items() if not nm.startswith('["formed"') and vv==int(k[1])),None)
    if eq is not None:e['formed']=json.loads(eq)
  if i==34 and row=='get.inside':e['chose']=['formed',999999]
  if i==36 and 'formed' in e and e['formed']==['formed',1]:e['formed']=['formed',0]
  if i==37 and len(e.get('place',[]))==3 and e['place'][2]>1:e['place'][2]=1
 if i==40 and end.get('kind')=='cut' and end.get('axis')=='work' and end.get('deficits',[0,None])[1] not in [0,None]:end['deficits'][1]=0
 if i==41 and end.get('kind')=='cut' and end.get('axis')=='work' and any(z in ('add.natural','sub.natural') for z in end.get('rows',[])) and end.get('requested',[0,0])[1] is None:end['requested'][1]=1
 if i==43 and end.get('kind')=='cut' and end.get('axis')=='construction' and any(z in ('add.natural','sub.natural') for z in end.get('rows',[])):r['balances'][0]=max(r['balances'][0]-end['requested'][0],0)
 if i==48 and end.get('kind')=='interruption' and end.get('after')=='commit':end['committed']=[max(end['committed'][0]-1,0),end['committed'][1]]
 if i==49 and r:a['ordinary']['sample']=[[0,0],r['balances']]
 if i==50 and ev and 'sample' in a.get('linked-exact',{}) and a['linked-exact']['sample'][0]==[0,0]:a['linked-exact']['sample'][0]=ev[-1]['price']
 if i==51 and 'reads' in end:
  before=end['reads'];after=list(dict.fromkeys(map(namestr,before)));end['reads']=[json.loads(x) for x in after]
 if i==59 and 'grounds' in a.get('ordinary',{}):a['ordinary']={'report':'other'}
 return a
ids=[1,2,3,4,7,8,9,10,11,12,13,14,16,19,20,23,24,25,26,27,28,32,34,36,37,40,41,43,48,49,50,51,59]
print('id,documents_changed,first_start,first_original_answer_sha256,first_modified_answer_sha256')
for i in ids:
 changed=[]
 for s,a in zip(starts,expected):
  aa=mutate(i,s,copy.deepcopy(a))
  if canonical(aa)!=canonical(a):
   changed.append((a['name'],hashlib.sha256(canonical(a).encode()).hexdigest(),hashlib.sha256(canonical(aa).encode()).hexdigest()))
 print(f'M{i:02d},{len(changed)},'+','.join(changed[0] if changed else ['','','']))
