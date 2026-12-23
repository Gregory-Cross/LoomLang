from harness import *
from cases import *
d=base('outer-cut','a4-pair')
d['program']['definitions']['d']={'parameters':['x'],'root':'r','sites':{'r':['case_of','p','truth',[[0,'z']],'o'],'p':['prim','add',['a','b']],'a':['literal','one'],'b':['local','d.x'],'z':['literal','zero'],'o':['literal','one']}}
d['grant']={'W':3,'C':100}
b=written(d);fcntl.flock(lock,fcntl.LOCK_EX)
try:
 c,img,offer,h=comp(b,'ordinary')
 if img:
  a,m=command([str(img)],img.parent,offer,cap=10,ready=True)
  print(json.dumps({'exit':a['exit'],'lengths':[len(l)+1 for l in m.splitlines()],'kinds':[(json.loads(l).get('kind'),json.loads(l).get('transition')) for l in m.splitlines()],'sha256':a['sha256']}))
 else: print(json.dumps({'compile':c['exit']}))
finally:fcntl.flock(lock,fcntl.LOCK_UN)
