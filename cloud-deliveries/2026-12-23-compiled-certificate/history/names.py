"""names.py : under the base's evaluator, which members differ from the old run's record (LOOM_REPO old)."""
import sys,os,json,collections
sys.path.insert(0,os.environ["S"]+"/rig");import rig
c=collections.Counter()
def walk(x,y,p=""):
    if type(x) is type(y) is dict:
        for k in x.keys()|y.keys():
            if k not in x:c["only old: "+k]+=1
            elif k not in y:c["only new: "+k]+=1
            else:walk(x[k],y[k],k)
    elif type(x) is type(y) is list and len(x)==len(y) and not(x and x[0]=="formed" and x!=y):
        for u,v in zip(x,y):walk(u,v,p)
    elif x!=y:c["differs: "+p+(" (a formed name)" if type(x) is list and x and x[0]=="formed" else "")]+=1
for l in open(sys.argv[1]):
    b=rig.raw(json.loads(l));im=rig.image(b,"production")
    o=rig.reference(b,"ordinary")[1];g=rig.run(im,rig.a1_emit.prepare(b,"ordinary")[1])[1]
    for x,y in zip(o.splitlines(),g.splitlines(),strict=True):walk(json.loads(x),json.loads(y))
print(os.environ["LOOM_REPO"].split("/")[-1],dict(c))
