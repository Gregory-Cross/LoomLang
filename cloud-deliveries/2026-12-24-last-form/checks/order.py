"""An ordered stop at `hold` while storage fails, at every request in turn: does `memory guard` ever stand in the record of that event?   TREE through on_linux2.py's stand-ins"""
import sys, json
from pathlib import Path
from collections import Counter
import a1_offer, a4_ends, a4_storage as S
N=2**64+5; CASES={
 "mul":["prim","mul",["a","b"]],"divmod":["prim","divmod",["a","b"]],"zero":["prim","divmod",["a","z"]],"short":["prim","divmod",["b","a"]],"add":["prim","add",["a","b"]],"sub":["prim","sub",["a","b"]],"shl":["prim","shl",["b","t"]],"shr":["prim","shr",["a","t"]],"and":["prim","and",["a","b"]],
 "compare":["prim","compare",["a","b"]],"tuple":["tuple",["a","b"]],"case":["case","option",1,"a"],"length":["length","u"],"get":["get","u","z"],"call":["call","d",["a"]],"wrong":["prim","mul",["u","a"]]}
def doc(name,cause):
    sites=dict(n=CASES[name]); lit=dict(b="y",z="nought",t="two",u="pair")
    used=[x for x in json.dumps(CASES[name]).replace('"',' ').split() if x in("a","b","z","t","u")]
    for x in used: sites[x]=["local","d.x"] if x=="a" else ["literal",lit[x]]
    d=a4_ends.start("g-"+name,sites,"n",dict(x=N,y=2**33+1,nought=0,two=2)); d["pool"]["pair"]=["tuple",["x","y"]]
    if cause: d["context"]["schedule"]=dict(selection=["d","n",1],after="hold",cause=cause)
    return d
out=Path(sys.argv[1]); out.mkdir(); build,_=a1_offer.workshop(out); bad=0; seen=Counter()
for name in CASES:
    d=doc(name,"why"); p=build(name,d,"production",S.COUNTING); code,text,err,last,_,kept=S.run(p,S.offer(d,"ordinary"))
    assert code==0 and '"cause":"why"' in text,(name,code,err,text[-300:])
    c=Counter()
    for later in ("","\t"):
        for n in range(1,last+1):
            code,t,e,_,who,kept=S.run(p,S.offer(d,"ordinary"," "*n+later)); seen["runs"]+=1
            own=[json.loads(x) for x in t.split("\n")[:-1] if '"cause":"memory guard"' in x]; own=[x for x in own if x["kind"]=="private-event" and x["occurrence"]=="n"]
            c["memory guard at the event" if own else "exit %d, ordered line out"%code if '"after":"hold","cause":"why","outstanding"' in t else "exit %d, before it"%code]+=1; bad+=bool(own) or bool(kept)
    # control: without the order the guard does stand there for a forming event
    d=doc(name,None); wire=lambda b:S.offer(d,"ordinary",b); p2=build(name+"-free",d,"production",S.COUNTING); 
    k=S.run(p2,wire(""))[3] if name!="call" else 0
    c["control, no order: memory guard there"]=sum(any('"occurrence":"n"' in x and '"cause":"memory guard"' in x and '"private-event"' in x for x in S.run(p2,wire(" "*n))[1].split("\n")) for n in range(1,k+1))
    print(name,last,dict(c),flush=True)
print("bad",bad,dict(seen)); sys.exit(bad>0)
