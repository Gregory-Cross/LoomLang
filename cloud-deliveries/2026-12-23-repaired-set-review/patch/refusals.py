"""refusals.py OUT : eleven documents for refusals that the first review named as still unseen. Each differs from an accepted document in one place."""
import json,sys
from pathlib import Path
out=Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
def base(name): return {"batch":"freeze","start":name,"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"pool":{"n":1},"admissions":{"h":"n"},"offered":["h"],"grant":{"W":99,"C":99},"declarations":[],"program":{"entry":"d","definitions":{"d":{"parameters":["p"],"sites":{"x":["local","d.p"]},"root":"x"}}},"selection":["d","entry",1],"builtin_pool":[]}
def d(x): return x["program"]["definitions"]["d"]
def put(x,k,v): x[k]=v
F={"report-truth-declared-again":lambda x:put(x,"declarations",[["truth",2]]),
"an-else-is-a-site-or-null":lambda x:put(d(x),"sites",{"x":["case_of","s","option",[[0,"y"],[1,"z"]],5],"s":["local","d.p"],"y":["local","d.p"],"z":["local","d.p"]}),
"declarations-are-required":lambda x:x.pop("declarations"),
"null-is-no-list":lambda x:put(x,"builtin_pool",None),
"null-is-no-object":lambda x:put(x,"admissions",None),
"add-has-two-operands":lambda x:put(d(x),"sites",{"x":["prim","add",["y"]],"y":["local","d.p"]}),
"a-plain-definition-names-a-parameter-once":lambda x:(put(x["program"]["definitions"],"f",{"parameters":["q","q"],"sites":{"x":["literal","n"]},"root":"x"})),
"one-handle-is-offered":lambda x:put(x,"offered",[]),
"reader-no-true":lambda x:put(x["grant"],"W",True),
"reader-nothing-above-the-last-scalar":lambda x:put(x["context"],"build","@@"),
"a-stop-names-a-written-definition":lambda x:put(x["context"],"schedule",{"selection":["g","x",1],"after":"hold","cause":"c"})}
for n,f in F.items():
    x=base(n); f(x); (out/(n+".json")).write_bytes(json.dumps(x,ensure_ascii=False,separators=(",",":")).encode().replace(b"@@",b"\xf4\x90\x80\x80")+b"\n")
