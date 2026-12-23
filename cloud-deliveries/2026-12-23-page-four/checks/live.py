"""live.py EVALUATOR : which sites are live for the screen, and which values a start uses"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0]); import probe
from probe import t,base,D,ch
AN=lambda s:{ "k":["prim","and",["q","b2"]],"q":["case_of","s1","truth",[],"e1"],"s1":["literal","x"],"e1":["literal","x"],"b2":["literal","y"]}
def branch(d): D(d)["d"]["sites"].update(AN(0),c=["case_of","a","truth",[[0,"k"]],"n2"],n2=["literal","y"]); s=D(d)["d"]["sites"]; del s["n"],s["b"]; D(d)["d"]["root"]="c"; d["selection"][1]="a"
t('operand analysis in a branch not taken',2,ch(branch))
def uncalled(d): D(d)["g"]={"parameters":["z"],"root":"k","sites":AN(0)}
t('in a definition that nobody calls',0,ch(uncalled))
def rules(order,twice=False):
    def f(d):
        s=dict(AN(0),r=["literal","y"]); pat=[["var","v"],["var","v" if twice else "w"]]
        A={"patterns":pat,"body":"r"}; B={"patterns":[["con","truth",0,[]],["var","w"]],"body":"k"}
        D(d)["g"]={"parameters":["z","z2"],"rules":[A,B] if order else [B,A],"sites":s}; D(d)["d"]["sites"]=dict(a=["local","d.p"],a2=["local","d.p"],n=["call","g",["a","a2"]])
    return f
t('in a rule after a head of variables only',0,ch(rules(True)))
t('in a rule before it, not matched',2,ch(rules(False)))
def dead(d): uncalled(d); D(d)["d"]["sites"].update(c=["call","g",["a"]],t=["case_of","n","truth",[[0,"c"]],"o"],o=["literal","y"]); s=D(d)["d"]["sites"]; s["n"]=["literal","x"]; del s["b"]; D(d)["d"]["root"]="t"
t('in a definition called only in a branch not taken',2,ch(dead))
own=lambda d:(d["pool"].update(e=["tuple",[]],o=["case","option",2,0,"e"],w=["tuple",["y"]]))
def none(d,use):
    own(d); D(d)["d"]["sites"].update(n=["prim","or",["a","w"]],w=["tuple",["b"]])
    if use: d["builtin_pool"]=["o"]
last=lambda L:[f for l in L for f in l.get("fragments",[]) if f["phase"]=="Stage"][-1]["reference"]
t('own none only in the pool',0,ch(lambda d:none(d,0)),f=lambda L:last(L)==["builtin","none"])
t('own none in builtin_pool',0,ch(lambda d:none(d,1)),f=lambda L:last(L)=="o")
def pat(d): own(d); D(d)["g"]={"parameters":["z"],"rules":[{"patterns":[["con","option",0,[]]],"body":"r"}],"sites":{"r":["literal","y"]}}; D(d)["d"]["sites"]=dict(a=["local","d.p"],w=["tuple",["a"]],b=["literal","y"],o=["prim","or",["w","b"]],n=["call","g",["o"]])
none_of=lambda L:[f["reference"] for l in L if l.get("event")=="or" for f in l["fragments"] if f["phase"]=="Stage"][0]
t('a pattern option.0 is no use',0,ch(pat),f=lambda L:none_of(L)==["builtin","none"])
print('bad',probe.bad)
