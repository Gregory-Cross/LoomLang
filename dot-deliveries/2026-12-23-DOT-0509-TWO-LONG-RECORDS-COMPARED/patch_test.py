from harness import *
import os
# All mutation bytes are constructed deterministically in memory from the bound kept fixture.
dup=raw[:-2]+b',"kind":"public-projection"}\n'
for name,a,b,exits,err in cases+ [('duplicate-projection',dup,dup,(0,0),(False,False))]:
 r=one(a,b,exits,err)
 print(json.dumps(dict(name=name,result=r['conditional'],first=r['first'],error=r['exception'])))
