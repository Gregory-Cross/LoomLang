"""Independent one-document public-answer client; no oracle read."""
import json,sys
from pathlib import Path
p=json.loads(Path(sys.argv[-1]).read_text())
assert p['program']['definitions']['d']['sites']=={'a':['local','d.p'],'i':['literal','i'],'r':['get','a','i']}
assert p['selection']==['d','r',1]
pool=p['pool']
items=pool[p['admissions'][p['offered'][0]]][1]
i=pool['i']; result=pool[items[i]]
# one entry, local and literal, then in-range get at 2+bits(i)
debit=2+max(1,i.bit_length()); work=3+debit
out={'end':'returned','paid':{'work':work,'construction':0},'result':result}
if '--linked-exact' in sys.argv:
 out['selected_debit']=[debit,0];out['available']=[p['grant']['W']-work,p['grant']['C']]
if '--wrong' in sys.argv: out['result']+=1
print(json.dumps(out,sort_keys=True,separators=(',',':')))
