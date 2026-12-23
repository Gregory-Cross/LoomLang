"""usage: panel_strength.py DELIVERY. Would the author's 307 inputs see each dropped guard? And would five inputs on composites?"""
import json,sys
from interp import *; import plant,spec
d=sys.argv[1];rows=[json.loads(l) for l in open(d+'/CERTIFICATES-01.jsonl')]
L=K('pcert',0,());c=lambda n,g,*r:(n,K('claim',0,K('pcert',1,(g,r))))
MINE=[c(9,8,(2,3,1,L)),c(9,8,(8,1,1,L)),c(9,8,(2,3,4,L)),c(15,4,(2,1,7,L)),c(4,2,(3,1,1,spec.cert(3))),c(4,5,(3,1,1,spec.cert(3))),(4,K('claim',0,L)),(6,K('claim',1,(2,2)))]
NAMES=['9 wrong quotient','9 composite child','9 low order','15 short product','4 no Fermat','4 with g=5','4 leaf','6=2x2']
g=lambda f,x:(lambda v:v.ch if type(v) is K and v.ch in('prime','composite','unknown') else 'no')(f(x))
for ed in 3,4:
    p=json.load(open(f'{d}/PROGRAM-E{ed}.json'))
    print('E%d'%ed,'my eight inputs on the right program:',[g(Fast(p),x) for x in MINE])
    for df,s,what,q in plant.plants(p,'drop',None):
        f=Fast(q);hit=[r['id'] for r in rows if g(f,val(r['input']))!=r['expected'].replace('refused','no')];m=[n for n,x in zip(NAMES,MINE) if g(f,x)!='no']
        print('E%d'%ed,df,s,what,'| author panel sees it:',len(hit),hit[:2],'| my eight:',m)
