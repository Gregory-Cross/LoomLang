import json
from model import *
cases=[0,16,32,48,64,80,96,13,12,14,15,159,175]
rows=[]
for i in cases:
 p=program(i);t=Ref(p).run();m=Machine(p,t,Compiler(p));checks,ph=m.run()
 rows.append(dict(program=i,end=t[-1][1],stop_cause=t[-1][2][0] if t[-1][1]=='stop' else None,
                  checks=checks,provisional=ph['producer-provisional'],complete=ph['producer-position'],passes=ph['pass-clear'],jumps=ph['jump-adopt'],sample_hit=m.sample is not None))
print(json.dumps(rows,indent=2))
