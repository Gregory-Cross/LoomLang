"""Reader predictions frozen before executable hand comparison. No raw records."""
from panel import Build
from count import Count
from alive import Run
def make(body,L,v=7,setup=None):
 b=Build()
 if setup:setup(b)
 b.definition('main',['x'],body);d=b.doc('hand',v);d['grant']['L']=L;return d
x=('v','x');t=('v','t');n=lambda z:('n',z);u=('tuple',x)
cases=[]
def add(name,body,L,checks,peak,v=7,setup=None):
 cases.append((name,make(body,L,v,setup),checks,peak))
for L in [3,4]:add('length-'+str(L),('length',u),L,[1,3,4],min(L,4))
for L in [3,4]:add('div0-'+str(L),('divmod',x,n(0)),L,[1,4],1 if L==3 else 4)
for init,checks in [(u,[1,3,6]),(('add',x,n(1)),[1,5,8,11])]:add('div0-retain',('let','t',init,('tuple',('divmod',t,n(0)),t)),100,checks,max(checks))
add('lexical-call',('let','t',u,('call','i',x)),5,[1,3,6],3,setup=lambda b:b.definition('i',['y'],('v','y')))
add('equal-formed-get',('get',('tuple',u,u),n(0)),100,[1,3,5,8],8)
for L in [5,7]:add('self-tail-'+str(L),('call','go',x,x),L,[1,3,5,7],L,('c','option',2,1,('c','option',2,1,7)),lambda b:b.definition('go',['in','carry'],('call','go',('v','v'),('tuple',('v','v'))),rules=True))
for name,d,requests,peak in cases:
 z=Count(d).run();a=Run(d).run();got=[sum([v,c,g]) for v,c,g,_ in z.checks]
 assert got==requests and z.peak==peak and z.events==a.events and z.end==a.end and z.peak==a.largest,(name,got,z.peak)
 print(name,'requests',got,'peak',peak,'matched')
print(len(cases),'of',len(cases))
