import sys, json, kit, subprocess
from kit import L,K
exe=sys.argv[1]
def run(doc, obs="ordinary"):
    d=kit.raw(doc); p=subprocess.run([exe,"LL/t",obs,"program-stdin",str(len(d))],input=d,capture_output=True)
    return p.returncode,[json.loads(x) for x in p.stdout.splitlines()],p.stderr.decode()
for t,i,v in [((5,6,7),1,9),((5,6,7),3,9),((5,6,7),4,9),((),0,()),((),1,2),(4,1,2),((1,),(),2),((5,6,7),2**70,1)]:
  for W,C in [(10**6,10**6),(10**6,2),(8,99)]:
    doc=kit.start({"m":(("x",),("put",("get","x",L(0)),("get","x",L(1)),("get","x",L(2))))},"m",(t,i,v),W,C,profile="x-put-pair")
    c,r,e=run(doc); print(t,i,v,W,C,c,e[:200], r and r[-1].get("projection"), [x["phase"]+str(x["requested"])+str(x["deficits"]) for x in r if x.get("event")=="put"])
print(json.dumps([x for x in run(kit.start({"m":(("x",),("put","x",L(0),"x"))},"m",(1,),99,99,profile="x-put-pair"))[1] if x.get("event")=="put"][0]["fragments"]))
print(run(kit.start({"m":(("x",),("put","x",L(0),"x"))},"m",(1,),99,99)))
