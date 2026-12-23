import sys,json;sys.path[:0]=['..','../../../ev']
from build import *;from loomrun import run
p=json.load(open('p2.json'));P=Pool(p['pool']);L=lambda n:('lit',P.put(n))
g=lambda i:('get',('v','in'),L(i))
Z=lambda n:('zrow',0,n) if n>=0 else ('zrow',1,-n-1)
# mean of three signed integers as fraction, floor-ish quotient, remaining part, compared with raw fraction f
body=('let','s',('call','add',('call','add',g(0),g(1)),g(2)),
 ('let','qr',('call','div',('v','s'),('call','fromnat',L(3))),
 ('case',('call','frac_read',('tup',('v','s'),L(3))),'qout',[(0,'m',
   ('case',('call','frac_read',g(3)),'qout',[(0,'f',
     ('case',('call','frac_fromint',('get',('v','qr'),L(0))),'qout',[(0,'qf',
        ('case',('call','frac_sub',('v','m'),('v','qf')),'qout',[(0,'rest',
           ('tup',('v','m'),('v','qr'),('v','rest'),('call','frac_cmp',('v','rest'),('v','f')),('call','cmp',('v','s'),('call','fromnat',L(3)))))],('tup',L(4))))],('call','frac_fromint',('get',('v','qr'),L(0)))))],('tup',L(2))))],('tup',L(1)))))
defs=dict(p['program']['definitions']);defs['main']=define('main',['in'],body)
for inp in [('t',Z(-7),Z(2),Z(-6),('t',Z(4),8)),('t',Z(10**40),Z(5),Z(0),('t',Z(-3),9)),('t',Z(0),Z(0),Z(0),('t',Z(0),7)),('t',Z(1),Z(0),Z(0),('t',Z(1),0))]:
    r=run(start(defs,p['declarations'],P.p,inp));print(r['status'],r['stderr'][:300],r['paid'],json.dumps(r['result'])[:900])
