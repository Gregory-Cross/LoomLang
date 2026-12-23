"""(d) PRICE.md's edgeless family, and the author's 250 inputs again on the reviewer's evaluator."""
from hom import *
def un(x): return x if type(x) is int else Case(x['case'][0],x['case'][1],un(x['case'][2])) if type(x) is dict else tuple(map(un,x))
P=prog(); pre={}
for l in open(os.path.join(FOLDER,'restored','PREDICTIONS.jsonl')): q=json.loads(l); pre[q['key']]=q
same=ref=acc=0
for r in json.load(open(os.path.join(FOLDER,'PANEL.json'))):
    m=P.run(un(r['input'])); q=pre[r['key']]; same+=m[2:]==(q['W'],q['C'],q['E']); a=accepted(m); acc+=a; ref+=not a; assert a==(r['expected'] is not None)
print('author inputs: accepted',acc,'refused',ref,'prices equal to the predictions',same)
def flat(n): return build(n,(),())
last=None
for n in list(range(1,260)):
    w=P.run(flat(n))[2]
    if last and w<=last: print('W not larger at',n,last,w)
    last=w
for n in (4096,4097,6000,7350,7351,7352,8191,8192): r=P.run(flat(n)); print(n,r[2:],'over 10M' if r[2]>10**7 else 'fits',flush=True)
if len(sys.argv)>3:
    r=e3.native(doc(flat(7351)),timeout=1500); print('native 7351',r[0],(r[1] or '')[:40],r[2:]); r=e3.native(doc(flat(7352)),timeout=1500); print('native 7352',r)
