from harness import *
from cases import *
import sys
for profile in ('a3a-pair','a3b-pair','a4-pair'):
 for after in ('before-quote','hold','commit'):
  d=base('sched-'+profile+'-'+after,profile);d['context']['schedule']={'selection':['d','v',1],'after':after,'cause':'test-stop'}
  for o in ('ordinary','linked-exact'): print(json.dumps(trial(d,o,False)),flush=True)
# Scoped diagnostic limit at closing record, then restore source.
p=S/'compiler/m2/runtime/a1_analysis.h';s=p.read_text();p.write_text(s.replace('out.limit=A1_RECORD_BYTES;','out.limit=kind==15?1:A1_RECORD_BYTES;',1))
try:
 d=base('outer-cut','a4-pair')
 d['program']['definitions']['d']={'parameters':['x'],'root':'r','sites':{'r':['case_of','p','truth',[[0,'z']],'o'],'p':['prim','add',['a','b']],'a':['literal','one'],'b':['local','d.x'],'z':['literal','zero'],'o':['literal','one']}}
 d['grant']={'W':3,'C':100}
 print(json.dumps(trial(d,'ordinary',False)),flush=True)
finally:p.write_text(s)
