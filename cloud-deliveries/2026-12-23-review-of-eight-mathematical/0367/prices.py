"""(d) prices of the ten shapes: author's inputs and own certificates, model and native; PRICE.md bound."""
from hom import *
import time
rowsA=[r for r in json.load(open(os.path.join(FOLDER,'PANEL.json'))) if r['cohort']=='shape']
def un(x): return x if type(x) is int else Case(x['case'][0],x['case'][1],un(x['case'][2])) if type(x) is dict else tuple(map(un,x))
claimed={r['key']:(r['W'],r['C'],r['E']) for r in json.load(open(os.path.join(FOLDER,'PRICE-CHECK.json')))}
P=prog()
for r in rowsA:
    x=un(r['input']); t=time.time(); m=P.run(x); k=r['key']; assert x[1]==named()[k][1] or k in('RP2','Klein')
    nn=e3.native(doc(x),timeout=400)
    ok=accepted(m) and m[2:]==claimed[k] and nn[2:]==claimed[k] and nn[0]=='result' and nn[1]==e3.show(m[1])
    print(k,'claimed',claimed[k],'native',nn,'verdict',verdict(x),'AGREE' if ok else 'DIFFER',f'{time.time()-t:.1f}s',flush=True)
