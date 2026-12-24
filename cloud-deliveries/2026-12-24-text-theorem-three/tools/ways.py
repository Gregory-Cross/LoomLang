"""Which ways do the choices of the measured runs take? And does the comparison notice an image with one changed line of a choice?
usage: ways.py TREE EVALUATOR STARTS..."""
from image import *
import collections
from concurrent.futures import ThreadPoolExecutor
docs=[json.loads(l) for f in sys.argv[3:] for l in open(f)]
def kinds(d):
    c=collections.Counter()
    for l in run.ask_evaluator(EVALUATOR,raw(d),"ordinary")[1].splitlines():
        l=json.loads(l)
        if "selection" in l: c[l["selection"]["kind"]]+=1
        elif l.get("transition") in ("analysis-enter","analysis-subject-cut"): c[l["transition"]]+=1
    return c
with ThreadPoolExecutor(3) as e: print("lines of choices in",len(docs),"starts:",dict(sum(e.map(kinds,docs),collections.Counter())))
from real import choice, ways
s=ways(); s["pool"]={"one":1,"p":["case","option",2,1,"seven"],"seven":7,"input":["tuple",["one","p"]]}
want=evaluator(s); print("the test program itself:",image(s,(),"w")==want)
for what,edits in (("arm variable's cell",[("arms_11[]={{1,1,","arms_11[]={{1,4,")]),("two arms exchanged",[('{{1,1,"main.a.b0"},{0,1,"main.a.b1"}}','{{0,1,"main.a.b1"},{1,1,"main.a.b0"}}')]),
    ("an alternative",[('{{1,1,"main.a.b0"},{0,1','{{0,1,"main.a.b0"},{1,1')]),("no announcement",[("if(!a1_enter(r,&f,11)) goto stop;\n","")])):
    try: got=image(s,edits,what)
    except SystemExit as e: print(what,"doesn't build"); continue
    print(what,": noticed" if got!=want else ": THE SAME RECORD",[(v[0],v[2][:60]) for v in got.values()][:1])
