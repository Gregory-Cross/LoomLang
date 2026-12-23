from unified import *
from tasks import U
from programs import *
import json
# independently fixed event schedule for main(x)=for i<x do i yield row, no body construction
def plan(n,schedule):
 q=[('entry',1,0),('local',1,0)]
 q+= [('row.header',1,1)] if schedule=='I' else [('count.read',max(1,n.bit_length())+1,0),('row.reserve',n+1,n+1)]
 for i in range(n):
  b=max(1,i.bit_length());q.extend([('for.turn',1+b,b),('local',1,0),('row.append' if schedule=='I' else 'row.fill',b+(schedule=='I'),int(schedule=='I'))])
 return q
def price(q,W,C):
 w=c=E=0
 for k,a,b in q:
  d=[max(0,w+a-W),max(0,c+b-C)]
  if any(d):return dict(kind='stop',event=k,paid=[w,c],E=E,axis='work' if d[0] else 'construction',deficits=d,request=[a,b])
  w+=a;c+=b;E+=1
 return dict(kind='return',paid=[w,c],E=E)
def plans():
 for n in (0,1,2,3):
  for s in ('I','U'):
   q=plan(n,s);W=sum(a for k,a,b in q);C=sum(b for k,a,b in q)
   for w in range(W+2):
    for c in range(C+2):
     yield dict(n=n,schedule=s,grant=[w,c],expected=price(q,w,c))
if __name__=='__main__':
 import sys
 if sys.argv[1]=='freeze':
  for r in plans():print(json.dumps(r))
 else:
  for r in map(json.loads,open(sys.argv[2])):
   d={'main':F('x',U('row',r['schedule'],V('x'),None,V('i')))};m=Unified(d,grant=r['grant'],trace=True);v=m.run(r['n']);q=r['expected'];a=dict(kind=v['kind'],paid=m.paid,E=m.events)
   if v['kind']=='stop':a.update(event=v['event']['event'],axis=v['axis'],deficits=v['event']['deficits'],request=v['event']['request'])
   assert a==q,(r,a)
   if a['kind']=='stop':assert not any(x['kind']=='loop-finalize' for x in m.trace)
   print(json.dumps(dict(r,actual=a,match=True)))
