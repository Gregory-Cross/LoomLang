import json
def N(x):return ['nat',x]
def L(x):return ['local',x]
def T(*x):return ['tuple',*x]
def F(n,s,b):return ['for',n,s,b]
def B(t,b,e):return ['branch',t,b,e] # option.1 binds 'payload', else for option.0; outside option returns none 
def Tag(v):return ['tag',v]
def C(x):return ['call',x]
def Let(a,b):return ['let',a,b]
cases=[]
def add(name,ast,w=90,c=60,select=['d0.r.turn',1],hook=None):
 cases.append(dict(id=f'P{len(cases)+1:02}',name=name,ast=ast,grant=[w,c],selection=select,hook=hook))
add('zero',F(N(0),N(7),L('x')))
add('one',F(N(1),N(7),L('x')))
add('two',F(N(2),N(7),L('x')))
add('three',F(N(3),N(7),L('x')))
add('four',F(N(4),N(7),L('y')))
add('non-natural bound',F(T(),N(7),L('y')))
add('non-natural seed with paid tuple',F(T(),T(N(1),N(2)),L('y')))
add('non-natural seed stop',F(T(),N(7),L('y')),3,10)
add('zero seed stop',F(N(0),N(7),L('x')),2,10)
add('entry work refused',F(N(1),N(7),L('x')),0,0)
add('bound work refused',F(N(1),N(7),L('x')),1,10)
add('both turn deficits',F(N(1),N(7),L('x')),3,0)
add('turn construction deficit',F(N(1),N(7),L('x')),90,0)
add('first turn work deficit',F(N(1),N(7),L('x')),4,60)
add('body read work deficit',F(N(1),N(7),L('x')),5,60)
add('first turn exact otherwise',F(N(1),N(7),L('x')),6,1)
add('second turn construction deficit',F(N(2),N(7),L('y')),90,1, ['d0.r.turn',2])
add('third turn width boundary',F(N(3),N(7),L('y')),90,3,['d0.r.turn',3])
add('third turn exact C',F(N(3),N(7),L('y')),90,4,['d0.r.turn',3])
add('before first turn quote',F(N(1),N(7),L('x')),90,60,hook=['d0.r.turn',1,'before'])
add('after hold',F(N(1),N(7),L('x')),90,60,hook=['d0.r.turn',1,'hold'])
add('after commit',F(N(1),N(7),L('x')),90,60,hook=['d0.r.turn',1,'commit'])
add('after second commit',F(N(3),N(7),L('y')),90,60,['d0.r.turn',2],['d0.r.turn',2,'commit'])
add('unreached hook',F(N(0),N(7),L('x')),90,60,hook=['d0.r.turn',1,'hold'])
add('nested 2x2',F(N(2),N(7),F(N(2),L('y'),L('x'))),90,60,['d0.r.2.turn',3])
add('nested inner bound from outer index',F(N(3),N(7),F(L('x'),L('y'),L('x'))))
add('nested outer zero',F(N(0),N(7),F(N(3),N(9),L('x'))))
add('nested inner cut',F(N(2),N(7),F(N(2),L('y'),L('x'))),9,60,['d0.r.2.turn',1])
add('loop in selected branch',B(Tag(N(2)),F(L('payload'),N(7),L('x')),N(9)),90,60,['d0.r.1.turn',2])
add('loop in unselected branch',B(N(3),F(N(2),N(7),L('x')),N(9)))
add('branch in loop select payload',F(N(2),N(7),B(Tag(L('x')),L('payload'),L('y'))))
add('branch in loop wrong choice',F(N(2),N(7),B(L('x'),N(1),N(9))))
add('tuple producing',F(N(2),T(),T(L('y'),L('x'))))
add('tuple ordered repeated field',F(N(1),N(7),T(L('x'),L('x'))))
add('tuple body refused',F(N(1),N(7),T(L('x'),L('y'))),90,2)
add('bound comes from call',F(C(N(3)),N(7),L('x')))
add('call bound cut',F(C(N(3)),N(7),L('x')),3,60)
add('call in body',F(N(2),N(7),C(L('x'))))
add('loop in argument',C(F(N(2),N(7),L('x'))),90,60,['d0.r.0.turn',2])
add('let capture outer y',F(N(2),N(7),Let(L('y'),F(N(1),L('z'),T(L('z'),L('x'))))))
assert len(cases)==40
json.dump(cases,open('delivery/PANEL.json','w'),indent=2)
