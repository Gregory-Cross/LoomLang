"""usage: added_on_evaluator.py LOOMRUN_DIR AUTHOR_DIR : the added inputs on the reference evaluator."""
import sys,json,collections
sys.path[:0]=[sys.argv[1]];import loomrun
from graphrun import *
doc=json.load(open(sys.argv[2]+'/PROGRAM.json'));N=collections.Counter()
for x in json.load(open('added-inputs.json')):
    if x['id']=='one-prime-multi': N['left out here, 409 MB record, see stream.py']+=1;continue
    v=eval(x['value']);r,W,C,E=metered(doc,v);e=loomrun.run(start(doc,v,W,C));want='answer.%s(⟨⟩)'%x['tag']
    ok=e['status']=='return' and e['paid']==[W,C] and e['commits']==E and str(e['result'])==show(r) and ((show(r)==want) if x['tag'] is not None else not show(r).startswith('answer'))
    N['as expected' if ok else 'WRONG']+=1;print(x['id'],show(r),W,C,E,ok)
print(dict(N))
