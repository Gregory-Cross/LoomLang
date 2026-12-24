"""Compare page-only reader predictions to model, no author alive.py."""
from compare import Model
from count import nat,case
import json
x=('v','x');a=('v','a');t=('v','t');u=('v','u');one=('tuple',x)
def loop(wrap):
 v=case('option',2,1,case('option',2,1,nat(7)))
 return {'main':(['x'],('call','loop',x,x)),'loop':(['$a','$b'],('call','loop',('v','v'),('tuple',('v',wrap))))},v
base={'i':(['y'],('v','y')),'g':(['y'],('v','y'))}
rows=[]
def test(name,defs,v,expected,L=10**12):
 m=Model(defs,L);m.start([v]);got=[a+b+c for a,b,c,ok in m.checks]
 assert got==expected,(name,got,expected)
 rows.append({'name':name,'checks':got,'peak':m.peak,'L':L})
def plain(name,body,expected,more={},val=7,L=10**12):
 test(name,{'main':(['x'],body),**more},nat(val),expected,L)
plain('lead1',('let','a',('tuple',x,x),('tuple',a,a)),[1,4,7])
plain('lead2',('get',('tuple',one,one),('n',0)),[1,3,5,8])
plain('lead3',('let','a',one,('call','i',x)),[1,3,6],base)
plain('lead4',('ifcase',('some',x),'p',('tuple',('v','p')),('n',0)),[1,3,3])
plain('lead5-L3',('len',one),[1,3,4],L=3)
plain('lead5-L4',('len',one),[1,3,4],L=4)
d,v=loop('v');test('lead6',d,v,[1,3,5,7])
plain('reader1',('let','t',('tuple',x,x),('let','u',('tuple',t,t),('tuple',u,t))),[1,4,7,10])
plain('reader2',('tuple',('let','t',one,t),('let','u',one,u)),[1,3,5,8])
plain('reader3',('let','t',one,('call','g',x)),[1,3,6],base)
plain('reader4',('call','g',x),[1,3,5,7],{'g':(['y'],('call','h',('v','y'))),'h':(['z'],('tuple',('v','z')))})
d,v=loop('w');test('reader5',d,v,[1,3,5,7])
plain('reader6',('let','t',one,('add',('call','g',x),('call','g',x))),[1,3,6,9,10,13,13],{'g':(['y'],('add',('v','y'),('n',1)))},3)
print(json.dumps(rows,indent=2))
