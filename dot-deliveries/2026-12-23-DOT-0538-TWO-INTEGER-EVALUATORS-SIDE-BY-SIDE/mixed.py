'''Frozen 2,000 new mixed programs, no observed output consumed.'''
import sys,random,json,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent/'model'))
from generate import doc
rng=random.Random(538)
for i in range(2000):
 x=rng.randrange(1,128); y=rng.randrange(1,128); n=i%8
 d=doc('mixed-'+str(i),'icompare',-x,y);d['batch']='dot0538';d['grant']={'W':100000,'C':100000};z=d['program']['definitions']['d'];s=z['sites'];d['pool']['zero']=0
 if n==0:pass # negative vs natural
 elif n==1: # old natural addition result as integer
  d['pool']['x']=x; y=0;d['pool'].pop('y');s['b']=['literal','zero'];s['sum']=['prim','add',['a','b']];s['z']=['literal','zero'];s['r']=['prim','isub',['z','sum']]
 elif n==2: # signed computation yields zero, old add receives it
  d['pool']['y']=['negative',y] if y!=x else ['negative',x];d['pool'].pop('y');s['b']=['literal','x'];s['same']=['prim','isub',['a','b']];s['z']=['literal','zero'];s['r']=['prim','add',['same','z']]
 elif n==3: # natural zero from old sub, compared with new zero
  d['pool']['x']=x;s['b']=['literal','x'];d['pool'].pop('y');s['old']=['prim','sub',['a','b']];s['z']=['literal','zero'];s['new']=['prim','ineg',['z']];s['r']=['prim','icompare',['old','new']]
 elif n==4: # tuple of integer and natural; select negative first
  s['t']=['tuple',['a','b']];s['z']=['literal','zero'];s['item']=['get','t','z'];s['r']=['prim','iabs',['item']]
 elif n==5: # list represented as tuple, length
  s['t']=['tuple',['a','b']];s['r']=['length','t']
 elif n==6: # nested tuple list member, compare natural to negative
  s['t']=['tuple',['a','b']];s['outer']=['tuple',['t']];s['z']=['literal','zero'];s['item']=['get','outer','z'];s['index']=['literal','zero'];s['sel']=['get','item','index'];s['cmp']=['literal','zero'];s['r']=['prim','icompare',['sel','cmp']]
 else: # absolute negative becomes old natural multiplicand
  s['abs']=['prim','iabs',['a']];s['r']=['prim','mul',['abs','b']]
 for obs in ['ordinary','linked-exact']:
  print(json.dumps({'suite':'mixed','name':d['start'],'scenario':'ample','op':str(n),'observer':obs,'doc':json.dumps(d,separators=(',',':'))},separators=(',',':')))
