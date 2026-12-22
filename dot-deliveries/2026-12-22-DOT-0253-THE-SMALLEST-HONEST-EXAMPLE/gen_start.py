"""Author-generated start document, using exactly the grammar in E3-a."""
import json
from pathlib import Path

site = {}
def put(name, node):
    assert name not in site
    site[name] = node
    return name
def local(name, binder): return put(name, ["local", binder])
def literal(name, label): return put(name, ["literal", label])
def prim(name, op, a, b): return put(name, ["prim",op,[a,b]])
def call(name, f, args): return put(name,["call",f,args])
def case(name, subj, branch, other): return put(name, ["case_of",subj,"order",[[0,branch]],other])

# main(z) = check(z,z,1). Distinct written local reads provide
# distinct paid argument witnesses even when the two values coincide.
call("start","check",[local("i","main.z"), local("s","main.z"),literal("d","n1")])
main={"parameters":["z"],"sites":site,"root":"start"}

site={}
# check(i,s,d): compare s with 126. Non-less returns false.
cl=prim("sCompare","compare",local("sTest","check.s"),literal("sLimit","n126"))
iCmp=prim("iCompare","compare",local("iTest","check.i"),literal("iLimit","n63"))
t=prim("tInit","add",local("sAdd","check.s"),local("dAdd","check.d"))
tCmp=prim("tCompare","compare",local("tTest","check.t"),literal("tLimit","n127"))
def recurse(prefix, residue):
    ni=prim(prefix+"I","add",local(prefix+"I0","check.i"),literal(prefix+"I1","n1"))
    nd=prim(prefix+"D","add",local(prefix+"D0","check.d"),literal(prefix+"D2","n2"))
    return call(prefix+"Call","check",[ni,residue,nd])
low=recurse("low",local("lowS","check.t"))
high=recurse("high",prim("highS","sub",local("highS0","check.t"),literal("highS1","n127")))
mod=case("mod",tCmp,low,high)
step=put("t",["let",t,mod])
end=case("end",iCmp,step,literal("yes","n1"))
root=case("test",cl,end,literal("no","n0"))
check={"parameters":["i","s","d"],"sites":site,"root":root}

doc={
 "batch":"DOT0253","start":"square127",
 "context":{
    "admission":"desk-admission","admission_map":"desk-map",
    "build":"desk-model-only","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},
    "export":"b","program":"square127","schedule":"no-external-interruption","scope":"serial-root"},
 "pool":{"n0":0,"n1":1,"n2":2,"n63":63,"n126":126,"n127":127,
         "empty":["tuple",[]],"none":["case","option",2,0,"empty"]},
 "admissions":{"input":"n0"},"offered":["input"],"grant":{"W":50000,"C":10000},
 "declarations":[],"program":{"entry":"main","definitions":{"main":main,"check":check}},
 "selection":["main","entry",1],"builtin_pool":["empty","none"]}
Path("START.json").write_bytes((json.dumps(doc,ensure_ascii=False,separators=(",",":"))+"\n").encode())
