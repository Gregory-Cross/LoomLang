"""Edges of the refusal rule: how our programs end on huge numbers, two grounds, B14, wrong commands."""
import json,subprocess,sys,copy
sys.set_int_max_str_digits(0); S=sys.argv[1]; EV=S+"/ev-fin/evaluator"; RS=S+"/rust/release/loom-e3"
def base(p="a4-pair"):
    return json.loads('{"batch":"B","start":"s","context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"'+p+'"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"pool":{"x":13,"y":3},"admissions":{"h":"x"},"offered":["h"],"builtin_pool":[],"grant":{"W":2000,"C":200},"declarations":[],"program":{"entry":"d","definitions":{"d":{"parameters":["p"],"root":"n","sites":{"n":["prim","add",["a","b"]],"a":["local","d.p"],"b":["literal","y"]}}}},"selection":["d","n",1]}')
def go(d,obs="ordinary",ev=EV,key="B/s",raw=None,size=None):
    b=raw if raw is not None else json.dumps(d,separators=(",",":")).encode()
    if ev==RS:
        c=[RS]+(["--linked-exact"] if obs=="linked-exact" else [])
    else: c=[ev,key,obs,"program-stdin",str(size if size is not None else len(b))]
    p=subprocess.run(c,input=b,capture_output=True); return p.returncode,len(p.stdout),p.stderr[:170]
def show(n,*a,**k): print(n,"|",*go(*a,**k))
H=2**70
for prof in ("a4-pair",):
    d=base(prof); show("plain",d)
    for o in ("ordinary","linked-exact"):
        e=base(); e["selection"][2]=H; show("selection visit 2^70",e,o)
    e=base(); e["context"]["schedule"]={"selection":["d","n",H],"after":"hold","cause":"x"}; show("schedule visit 2^70",e)
    e=base(); e["declarations"]=[["t",H]]; show("count 2^70",e)
    e=base(); e["declarations"]=[["t",H]]; e["pool"]["z"]=["case","t",H,H-1,"x"]; show("stored case 2^70",e)
    e=base(); e["declarations"]=[["t",H]]; e["pool"]["z"]=["case","t",H,H,"x"]; show("stored case out of range",e)
    e=base(); e["grant"]={"W":10**5000,"C":10**5000}; show("grant 10^5000",e)
    e=base(); e["declarations"]=[["t",H]]; e["program"]["definitions"]["d"]["sites"]["n"]=["case","t",H-1,"a"]; del e["program"]["definitions"]["d"]["sites"]["b"]; show("written case 2^70",e)
    e=base(); e["pool"]["q"]=["natural",H,"1"]; show("natural width 2^70",e)
for prof,ev in (("a4-pair",EV),("a3b-pair",EV),("a3b-pair",RS)):
    e=base(prof); del e["grant"]["W"]; del e["admissions"]["h"]; show("two grounds "+prof+" "+ev[-9:],e,ev=ev)
    e=base(prof); f=e["program"]["definitions"]["d"]; f["sites"]["a"]=["case_of","c","truth",[[0,"z"]],None]; f["sites"]["c"]=["local","d.p"]; f["sites"]["z"]=["literal","x"]
    e["program"]["definitions"]["d"]["sites"]["a"]=["case_of","c","truth",[["v","z"]],None]; show("B14 "+prof+" "+ev[-9:],e,ev=ev)
b=json.dumps(base(),separators=(",",":")).encode()
show("short input",None,raw=b,size=len(b)+3); show("long input",None,raw=b,size=len(b)-3); show("size -1",None,raw=b,size=-1); show("size word",None,raw=b,size="x"); show("size 10^30",None,raw=b,size=10**30); show("size 9000000, short text",None,raw=b,size=9000000)
show("wrong key",base(),key="q"); show("wrong observer",base(),"tea"); show("wrong key, bad document",None,raw=b"{",key="q")
for c in ([EV],[EV,"a"],[EV,"B/s","ordinary","program-stdin"],[EV,"B/s","ordinary","tea","1"],[EV,"B/s","ordinary","program-stdin","1","2"]):
    p=subprocess.run(c,input=b,capture_output=True); print(c[1:],p.returncode,p.stderr[:150])
for lim in (40000,30000,20000,12000,9000,7000):
    p=subprocess.run(["bash","-c",f"ulimit -v {lim}; exec {EV} B/s ordinary program-stdin {len(b)}"],input=b,capture_output=True); print("ulimit",lim,p.returncode,len(p.stdout),p.stderr[:120])
