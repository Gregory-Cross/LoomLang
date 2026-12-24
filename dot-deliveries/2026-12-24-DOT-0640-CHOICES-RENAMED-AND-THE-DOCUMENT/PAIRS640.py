"""Ten frozen choice-pair comparisons; do not execute the documents."""
import copy,json
from check_choices import compare,Different
def doc(decl,pool,root,sites):
    return {"declarations":decl,"pool":pool,"builtin_pool":[],"program":{"entry":"m","definitions":{"m":{"parameters":["x"],"root":root,"sites":sites}}}}
a=doc([["mark",1]],{"empty":["tuple",[]],"tag":["case","mark",1,0,"empty"]},"out",{"out":["literal","tag"]})
def rename(d, mapping):
    r=copy.deepcopy(d)
    r["declarations"]=[[mapping.get(n,n),k] for n,k in r["declarations"]]
    for entry in r["pool"].values():
        if isinstance(entry,list) and entry[0]=="case":entry[1]=mapping.get(entry[1],entry[1])
    for de in r["program"]["definitions"].values():
        for node in de["sites"].values():
            if node[0]=="case":node[1]=mapping.get(node[1],node[1])
            if node[0]=="case_of":node[2]=mapping.get(node[2],node[2])
    return r
b=rename(a,{"mark":"badge"})
c=doc([["mark",2]],{"empty":["tuple",[]]},"out",{"out":["case","mark",1,"e"],"e":["literal","empty"]})
d=rename(c,{"mark":"badge"})
e=doc([["mark",1]],{"one":1},"out",{"out":["case_of","input","mark",[[0,"yes"]],None],"input":["local","m.x"],"yes":["literal","one"]})
f=rename(e,{"mark":"badge"})
g=doc([["red",2],["blue",2]],{"zero":0,"p":["case","red",2,0,"zero"],"q":["case","blue",2,1,"p"],"both":["tuple",["p","q"]]},"out",{"out":["literal","both"]})
h=rename(g,{"red":"blue","blue":"red"})
i=doc([["mark",1]],{"empty":["tuple",[]],"val":["case","mark",1,0,"empty"]},"out",{"out":["case","order",1,"payload"],"payload":["literal","val"]})
j=rename(i,{"mark":"badge"})
def edit(x,fn):
    z=copy.deepcopy(x);fn(z);return z
pairs=[
 (True,"literal",a,b),(True,"formation",c,d),(True,"analysis",e,f),(True,"nested swap",g,h),(True,"builtin fixed",i,j),
 (False,"merged names",g,rename(g,{"red":"blue","blue":"blue"})),
 (False,"builtin collision",a,rename(a,{"mark":"option"})),
 (False,"changed ordinal",c,edit(d,lambda x:x["program"]["definitions"]["m"]["sites"]["out"].__setitem__(2,0))),
 (False,"changed count",c,edit(d,lambda x:x["declarations"][0].__setitem__(1,3))),
 (False,"untranslated nested pool",g,edit(h,lambda x:x["pool"]["q"].__setitem__(1,"blue")))]
if __name__=="__main__":
    for want,name,A,B in pairs:
        try:got={"same":True,"mapping":compare(A,B)}
        except Different as e:got={"same":False,"reason":str(e)}
        assert got["same"]==want,(name,got)
        print(json.dumps(dict(name=name,expected=want,**got)))
