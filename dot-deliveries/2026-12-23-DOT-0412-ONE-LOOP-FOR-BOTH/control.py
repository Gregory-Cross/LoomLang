from unified import *
from tasks import U
from programs import *
import json
cases=[
 ('last-without-seed',U('last','I',L(2),None,V('i')),('pre-entry',[0,0])),
 ('wrong-bound-last',U('last','I',V('x'),L(7),V('i')),('return',[3,0])),
 ('wrong-bound-row',U('row','I',V('x'),None,V('i')),('return',[2,0])),
 ('zero-last',U('last','I',L(0),L(7),V('i')),('return',[3,0])),
 ('zero-row-I',U('row','I',L(0),L(7),V('i')),('return',[4,1])),
 ('zero-row-U',U('row','U',L(0),L(7),V('i')),('return',[6,1])),
 ('failure-I',U('row','I',L(2),None,C('unmatched',V('i'))),('failure',[7,2])),
 ('failure-U',U('row','U',L(2),None,C('unmatched',V('i'))),('failure',[12,4])),
]
for k,e,(kind,paid) in cases:
 d={'main':F('x',e),'unmatched':{'params':['a'],'rules':[{'patterns':[['con','option',1,[['var','v']]]],'body':V('v')}]}}
 m=Unified(d,trace=True);r=m.run(());assert r['kind']==kind and m.paid==paid,(k,r,m.paid,paid)
 print(json.dumps(dict(key=k,result=r,paid=m.paid,E=m.events,trace=m.trace),ensure_ascii=False))
