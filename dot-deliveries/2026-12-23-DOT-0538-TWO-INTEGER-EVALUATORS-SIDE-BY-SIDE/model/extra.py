import json,pathlib
from generate import doc
out=[]
# Ten independently written simple program meanings (each actual unary-entry root expression).
cases=[('remaining-stock',8,3),('ledger-credit',7,7),('remaining-time',9,0),('balance-deficit',2,5),('reverse-displacement',0,4),('bounded-coordinate',1,9),('signed-distance',-3,5),('remove-negative-credit',4,-2),('difference-negative',-6,-2),('signed-cross-zero',-2,-9)]
for n,x,y in cases:
 d=doc(n,'isub',x,y);d['grant']={'W':1000,'C':1000};out.append({'group':'typo','name':n,'doc':d})
for op in ['iadd','isub','imul','idivmod','icompare','ineg','iabs']:
 d=doc('wrong-'+op,op,4,None if op in ('ineg','iabs') else 0)
 d['pool']['x']=['tuple',[]];d['grant']={'W':100,'C':100}
 out.append({'group':'wrong-kind','name':d['start'],'doc':d})
for op in ['add','sub','compare','mul','divmod','shl','shr','and','or','xor']:
 d=doc('negative-old-'+op,op,-4,1);d['grant']={'W':100,'C':100};out.append({'group':'old-negative-kind','name':d['start'],'doc':d})
def base(n,x):
 d=doc(n,'idivmod',x,0);d['grant']={'W':10000,'C':10000};d['pool']['one']=1;d['selection']=['d','entry',1]
 return d,d['program']['definitions']['d']
d,z=base('zero-quotient-successor',7)
z['sites'].update({'zero':['literal','y'],'get':['get','r','zero'],'one':['literal','one'],'finish':['prim','iadd',['get','one']]});z['root']='finish'
out.append({'group':'zero-trial','name':d['start'],'doc':d})
d,z=base('zero-remainder-absolute',-7)
z['sites'].update({'one':['literal','one'],'get':['get','r','one'],'finish':['prim','iabs',['get']]});z['root']='finish'
out.append({'group':'zero-trial','name':d['start'],'doc':d})
d,z=base('zero-certificate-identity',7)
z['sites'].update({'l':['let','r','finish'],'p1':['local','d.l'],'p2':['local','d.l'],'z0':['literal','y'],'j1':['literal','one'],'q':['get','p1','z0'],'rem':['get','p2','j1'],'d0':['literal','y'],'mul':['prim','imul',['d0','q']],'sum':['prim','iadd',['mul','rem']],'original':['local','d.p'],'finish':['prim','icompare',['sum','original']]});z['root']='l'
out.append({'group':'zero-trial','name':d['start'],'doc':d})
for x in out:print(json.dumps(x,separators=(',',':')))
