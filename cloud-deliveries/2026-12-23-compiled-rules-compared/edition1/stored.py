"""Every start document stored in the repository, of the four profiles of edition 1: evaluator against program (ordinary, production)."""
import json,sys,os,collections
sys.path.insert(0,"/home/user/LoomLang/cloud-deliveries/2026-12-23-compiled-rules-compared/tools"); import rig
root=rig.REPO/"compiler/m2"; docs={}
def look(x):
    if type(x) is dict:
        if {"program","pool","context","batch","start"}<=set(x) and type(x["program"]) is dict: docs[rig.raw(x)]=x
        else:
            for v in x.values(): look(v)
    elif type(x) is list:
        for v in x: look(v)
for f in [*root.rglob("*.json"),*(rig.REPO/"reference").rglob("*.json"),*(rig.REPO/"docs").rglob("*.json")]:
    try: look(json.loads(f.read_bytes()))
    except ValueError: pass
c=collections.Counter()
def Q(b,x,y): pass
for b,x in docs.items():
    p=x["context"]["descriptors"]["profile"]
    if p not in rig.a1_emit.PROFILES: c["other edition"]+=1; continue
    try:
        o=rig.a1_emit.prepare(b,"ordinary")[1]; m=rig.image(b,"production")
        r=rig.reference(b,"ordinary"); g=rig.run(m,o)
        if r[0]==0==g[0] and r[1]!=g[1]: Q(b,r[1],g[1])
        c[p,"made",r[0],rig.judge(r,rig.run(m,o)) or "agree"]+=1
    except ValueError as e: c[p,"refused",str(e)[:60],"evaluator %s"%rig.reference(b,"ordinary")[0]]+=1
print(rig.M2)
for k,v in c.items(): print(v,k)
