"""usage: prices.py DELIVERY. (1) the ten power comparisons, with a linear program written here; (2) larger primes under a grant of 10^7."""
import json,sys,copy
from interp import *; import spec
d=sys.argv[1];P={ed:json.load(open(f'{d}/PROGRAM-E{ed}.json')) for ed in(3,4)}
A=json.load(open(d+'/POWER-COMPARISON.json'));P[3]['entry']='power_demo'
lin=copy.deepcopy(P[3]);L=lambda n:['literal',n];V=lambda n:['local','pow.'+n]
lin['definitions']['pow']={'parameters':['g','e','n'],'root':'r','sites':{'r':['case_of','q','truth',[[0,'m'],[1,'o']],None],
 'q':['case_of','c','order',[[0,'f0'],[1,'t1'],[2,'f2']],None],'c':['prim','compare',['e','z']],'e':V('e'),'z':L('zero'),'f0':L('false'),'t1':L('true'),'f2':L('false'),'o':L('one'),
 'm':['call','mmul',['g','k','n']],'g':V('g'),'k':['call','pow',['g2','s','n2']],'g2':V('g'),'s':['prim','sub',['e2','i']],'e2':V('e'),'i':L('one'),'n2':V('n'),'n':V('n')}}
good=0
for r in A:
    v,w,c,e=priced(P[3] if r['variant']=='binary' else lin,(r['g'],r['e'],r['n']))
    good+=[v,w,c,e]==[r['value'],*r['paid'],r['events']]
print('power comparison rows reproduced:',good,'of',len(A));P[3]['entry']='check'
for name,n in(('2^31-1',2**31-1),('3*2^30+1',3*2**30+1),('15*2^27+1',15*2**27+1),('2^61-1',2**61-1),('27*2^56+1',27*2**56+1),('10^9+7',10**9+7),('10^12+39',10**12+39)):
    if not spec.ok(n,spec.cert(n)): print(name,'no certificate');continue
    for ed in 3,4:
        try: v,w,c,e=priced(P[ed],(n,K('claim',0,spec.cert(n))),3*10**6)
        except OverflowError: print(name,'E%d'%ed,'more than 3,000,000 events');continue
        print(name,n,'E%d'%ed,v,'W',w,'C',c,'events',e,'within 10^7' if max(w,c)<=10**7 else 'NOT within 10^7')
