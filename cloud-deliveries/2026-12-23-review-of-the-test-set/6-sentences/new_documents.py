"""python3 -B new_documents.py : writes new-documents/*.json, one LF at the end each."""
import json
from pathlib import Path
OUT=Path(__file__).resolve().parent/"new-documents"
def doc(name,sites,defs=(),pool=None,grant=None,decl=(),sel=None,schedule="no-external-interruption",first=False,profile="a3b-pair"):
    d={"parameters":["p"],"sites":sites,"root":"x"}; defs=dict(defs)
    q=dict(batch="freeze",start=name,context=dict(admission="A",admission_map="M",build="B",descriptors=dict(canonical="K0",hash="H0",profile=profile),export="b",program="P",schedule=schedule,scope="serial-root"),
      pool=pool or {"n":1},admissions={"h":next(iter(pool)) if pool else "n"},offered=["h"],grant={"W":999,"C":99} if grant is None else grant,declarations=list(decl),
      program=dict(entry="d",definitions={**defs,"d":d} if first else {"d":d,**defs}),selection=sel or ["d","entry",1],builtin_pool=[])
    (OUT/(name+".json")).write_text(json.dumps(q,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
X={"x":["local","d.p"]}
doc("a-jump-that-swaps-its-arguments",{"x":["call","f",["y","z"]],"y":["local","d.p"],"z":["literal","o"]},
    {"f":{"parameters":["q","r"],"sites":{"x":["case_of","s","a",[[0,"t"]],"c"],"s":["local","f.q"],"t":["local","f.r"],"c":["call","f",["c1","c2"]],"c1":["local","f.r"],"c2":["local","f.q"]},"root":"x"}},
    pool={"i":["case","a",2,1,"n"],"o":["case","a",2,0,"n"],"n":1},decl=[["a",2]])
doc("report-a-choice-declared-twice",X,decl=[["b",2],["a",1],["a",1]])
doc("the-entry-is-written-second",{"x":["call","f",["y"]],"y":["local","d.p"]},{"f":{"parameters":["q"],"sites":{"x":["local","f.q"]},"root":"x"}},first=True)
F=lambda **s:{"f":{"parameters":["q"],"sites":s,"root":"x"}}
doc("a-dead-rule-body-reads-an-unbound-local",X,{"f":{"parameters":["q"],"sites":{"z":["literal","n"],"w":["local","f.r1.u"]},"rules":[{"patterns":[["var","y"]],"body":"z"},{"patterns":[["var","y"]],"body":"w"}]}})
doc("a-wrong-arity-precedes-a-missing-grant",X,F(x=["call","f",["y","z"]],y=["local","f.q"],z=["local","f.q"]),grant={})
doc("an-unbound-local-precedes-a-missing-grant",X,F(x=["local","f.p"]),grant={})
doc("a-literal-outside-the-pool-precedes-a-missing-grant",X,F(x=["literal","m"]),grant={})
P={"x":["tuple",["c","l","g","s","o"]],"c":["case","option",1,"a"],"a":["call","f",["b"]],"b":["local","d.p"],"l":["length","i"],"i":["literal","t"],"g":["get","g1","g2"],"g1":["literal","t"],"g2":["literal","z"],
   "s":["prim","sub",["m1","m1"]],"m1":["literal","n"],"o":["prim","compare",["o1","o1"]],"o1":["literal","n"]}
AT=dict(entry="entry",local="b",literal="i",call="a",tuple="x",case="c",length="l",get="g",sub="s",compare="o")
HAVE={("before-quote","call"),("before-quote","tuple"),("hold","entry"),("hold","call"),("hold","compare"),("commit","tuple")}
for after in ("before-quote","hold","commit"):
    for kind,site in AT.items():
        if (after,kind) not in HAVE:
            sel=["d",site,1]; doc("stop-%s-at-%s"%(after,kind),P,F(x=["local","f.q"]),pool={"n":2,"z":0,"t":["tuple",["n"]]},schedule=dict(selection=sel,after=after,cause="power-loss"),sel=sel)
# A formed case that equals a case of the document (y), none of the document (w) and an earlier formed case (z).
doc("a-formed-case-shares-no-name",{"x":["tuple",["y","z","w"]],"y":["case","a",1,"y1"],"y1":["literal","n"],"z":["case","a",1,"z1"],"z1":["literal","n"],"w":["case","option",0,"w1"],"w1":["literal","e"]},
    pool={"n":1,"c":["case","a",2,1,"n"],"e":["tuple",[]],"none":["case","option",2,0,"e"]},decl=[["a",2]])
