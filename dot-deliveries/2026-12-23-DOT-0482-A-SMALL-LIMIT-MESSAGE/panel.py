from harness import *
from cases import *
def add(profile,name):
 d=base(name,profile);d['program']['definitions']['d']={'parameters':['x'],'root':'r','sites':{'r':['prim','add',['a','b']],'a':['literal','one'],'b':['local','d.x']}}
 return d
p=[base('return-'+p,p) for p in ('a3a-pair','a3b-pair','a4-pair')]
for p0 in ('a3b-pair','a4-pair'):
 d=add(p0,'add-'+p0);p.append(d);d=copy.deepcopy(d);d['start']='short-'+p0;d['grant']['W']=0;p.append(d)
p += [pre(p0,'builtin') for p0 in ('a3a-pair','a3b-pair','a4-pair')]
p += [limit('far-shift'),limit('record-bytes',2000001),second_visit(),account()]
for d in p:
 for o in ('ordinary','linked-exact'):
  print(json.dumps(trial(d,o,False)),flush=True)
