import joint,lab,copy,sys
from two import two,jump
from joint import go
g=lab.grant; plan=lab.plan
base=[("nested",lab.own("nested",4)),("nj",lab.own("nested-jump",4)),("mutual",lab.own("mutual",5)),("rot",lab.own("rotate",2)),("two",two),("jump",jump)]
base=[(n,lab.four(d)) for n,d in base]
def combos():
    """a plan at each payment, with an allowance that is just short there, just enough, and one more"""
    for n,d in base:
        r=joint.lean([d])[0]["ordinary"]["run"]; ev=r["events"]; W,C=d["grant"]["W"],d["grant"]["C"]
        idx=range(0,len(ev),max(1,len(ev)//int(sys.argv[1])))
        for i in idx:
            e=ev[i]; w=W-e["after"][0]; c=C-e["after"][1]
            for a in ("before-quote","hold","commit"):
                for dw,dc in ((0,0),(-1,0),(0,-1),(-e["price"][0],0),(-1,-1)):
                    yield "%s %s %s W%+d C%+d"%(n,e["place"],a,dw,dc),g(plan(d,e["place"],a,"stack guard" if i%2 else "memory guard"),max(0,w+dw),max(0,c+dc)),64
if __name__=="__main__": go(combos())
