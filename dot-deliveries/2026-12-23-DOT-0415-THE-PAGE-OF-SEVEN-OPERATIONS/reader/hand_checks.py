"""Hand-derived finite controls, prepared without other artifacts."""
from evaluator import *
def run(op,x,y,W=999,C=999,**k):
    return event(op,nat(x,'x'),nat(y,'y'),W,C,Context(**k))
# a=b=1; exact funded division table
o,z=run('divmod',0,1);assert o['requested']==[64,5] and [v.natural for v in z.children]==[0,0]
# a=3,b=4: short p=5, R=7, T=40, gamma=14 => 68.
o,z=run('divmod',7,8);assert o['requested']==[68,7] and [v.natural for v in z.children]==[0,7]
o,z=run('divmod',7,0);assert o['requested']==[8,3] and z.children[0].reference==ZERO.reference
# a=2,b=2,p=4,R=4,T=32,gamma=16 => 56
o,z=run('mul',3,2);assert o['requested']==[56,3] and z.natural==6
o,z=run('mul',3,2,55,2);assert o['requested']==[56,None] and o['deficits']==[1,None]
o,z=run('mul',3,2,56,2);assert o['deficits']==[0,1] and o['holds_released']==[[56,0]]
for after in ('before-quote','hold','commit'):
    o,z=run('mul',3,2,56,3,after=after); assert ('commit' in o['terminal'])==(after=='commit')
o,z=run('shl',1,4,1,0);assert o['requested']==[None,None] and o['deficits']==[None,None]
o,z=run('shl',1,4,2,0);assert o['requested'][0] is not None
o,z=run('shr',1,4);assert o['fragments'][0]['header_size']['construction']==1 and not any(f['phase']=='SizePass' for f in o['fragments'])
for op,z0 in [('and',2),('or',7),('xor',5)]:
    o,z=run(op,6,3);assert z.natural==z0
for op in OPS:
    o,z=event(op,EMPTY,nat(8,'y'),999,0)
    assert o['requested']==[6,0] and z==NONE
print('hand controls pass')
