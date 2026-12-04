"""Exercise location paths below the independently pinned production intake."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from build_checker import ROOT, SOURCES, bootstrap


def vectors(interfaces, forms):
    def load(path):
        return json.loads(path.read_bytes())
    data = {name: load(interfaces / "P01" / filename) for name, filename in [
        ("graph","read.json"), ("mean","Mean.json"), ("labels","labels.json"),
        ("mm","Mm.json"), ("ma","Ma.json"), ("bound","bound.json"),
        ("representation","representation.json")]}
    data.update(form=load(forms / "P01/form.json"), mode=None)
    data["constants"] = data["form"]["constants"]
    data["visited"] = data["mean"]["reached_sites"]
    result, expected = [], {}
    def add(name, gate, edits, reason=None, where=None):
        row = deepcopy(data)
        for path, value in edits:
            target = row
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
        row.update(test=name, gate=gate)
        result.append(row)
        expected[name] = (gate,reason,where)
    def one(name, gate, path, value, reason, where):
        add(name, gate, [(path,value)], reason, where)
    def child(pos=1, instruction=1, site=1):
        return dict(block=0,site=site,instruction=instruction,argument=pos,caller_site="d0.n0")
    def occurrence():
        return dict(block=0,site=1,instruction=1,argument=1)
    call=dict(block=0,site=0,instruction=3)
    defs=["graph","definitions"]
    fdefs=["form","defs"]
    origin=["form","origins"]
    add("g1-baseline","G1",[])
    add("g2-baseline","G2",[])
    one("missing-call-site","W1",["mode"],"missing call site","missing call site",dict(block=0,instruction=3))
    one("missing-producer-site","W1",["mode"],"argument has no site","argument has no site",dict(call,argument=1))
    one("entry","G1",["form","entry"],1,"entry definition",dict(block=0))
    one("count","G1",fdefs,data["form"]["defs"][:1],"reached definition count",dict(block=1))
    one("definition-id","G1",fdefs+[1,0],0,"resolved definition id",dict(block=1))
    one("arity","G1",fdefs+[1,1],1,"source arity",dict(block=1))
    one("repeat-site","G1",defs+[0,"sites",0,2],[1,1],"independent source repeats a site",child(2,2,1))
    add("repeat-definition","G1",[(defs+[0,"sites",0,1],0),(fdefs+[0,2,3,3],0)],
        "independent graph exceeds the M1 call tree",dict(call,target_block=0))
    one("missing-step","G1",fdefs+[0,2],[["enter",0]],"missing source step",child())
    one("source-path","G1",origin+[2,3],[],"source argument path",child())
    one("source-operand","G1",fdefs+[0,2,3,4],[1,0],"call target and argument producers",dict(call,argument=1))
    one("source-target","G1",fdefs+[0,2,3,3],0,"call target and argument producers",call)
    one("source-literal","G1",fdefs+[0,2,2,3],1,"literal index",child(2,2,2))
    one("source-shape","G1",defs+[0,"sites",1],["local"],"source instruction",child())
    one("empty-operation","G1",defs+[0,"sites",1],[],"empty resolved source operation",child())
    one("field-at-site","G1",defs+[0,"sites",1],None,"expected an array",child())
    one("field-at-block","G1",defs+[0,"sites"],None,"expected an array",dict(block=0))
    one("missing-result","G1",["mode"],"no-output","source expression has no result",child())
    one("return","G1",fdefs+[0,3,1],0,"source result",dict(block=0,site=0,exit="return"))
    one("extra-step","G1",fdefs+[1,2],[["local",0,4,0],["local",1,4,0]],
        "block instruction coverage",dict(block=1,site=0,instruction=1))
    one("unreached-site","G1",defs+[1,"sites"],[["local",1,0],["local",1,1]],
        "unreached source site",dict(block=1,site=1))
    add("unreached-definition","G1",[(defs,data["graph"]["definitions"]+[data["graph"]["definitions"][1]]),
        (fdefs,data["form"]["defs"]+[data["form"]["defs"][1]])],
        "unreached source definition",dict(block=2))
    labels=data["labels"]["origins"]
    one("label-count-short","G2",["labels","origins"],labels[:2],"observer label count",occurrence())
    one("label-count-long","G2",["labels","origins"],labels+[[5,1,1,"x","d1.x"]],
        "observer label count",dict(block=1,site=1))
    one("label-row","G2",["labels","origins",2],None,"label-map origin row",occurrence())
    one("label-index","G2",["labels","origins",2,0],7,"occurrence-to-observer index",occurrence())
    event=["event:local-read","i","does","run"]
    add("guard-atom","G2",[([k,"entries"],[v for v in data[k]["entries"] if v!=event]) for k in ("ma","mm")],
        "source event missing from meaning guards",occurrence())
    cats=data["representation"]["permitted_runtime_entries"]
    one("guard-category","G2",["representation","permitted_runtime_entries"],[x for x in cats if x!="local-read"],
        "source event missing from permitted runtime categories",occurrence())
    add("unknown-guard-operation","G2",[(origin+[2,2],"new"),
        (["mean","operations"],["call","literal","local","new"])],
        "unknown paid source operation",occurrence())
    one("formal-scope","G2",["mean","definition_scopes",1,"formal_slots"],[0],"definition scopes",dict(block=1))
    one("unknown-extra-operation","G2",["mean","operations"],["absent",*data["mean"]["operations"]],
        "reached operations",{})
    # A manifest membership failure may already identify a paid occurrence.
    def without(doc, field):
        return [v for v in data[doc][field] if v != event]
    one("meaning-permission-at-event","G2",["bound","meaning_allow"],without("bound","meaning_allow"),
        "meaning guard permission",occurrence())
    one("retained-event","G2",["ma","entries"],without("ma","entries"),"retained meaning guard",occurrence())
    add("representation-event","G2",[(["mm","entries"],without("mm","entries")),
        (["ma","entries"],without("ma","entries")),
        (["representation","required_extras"],[event])],"representation closure",occurrence())
    one("artefact-event","G2",["mm","entries"],without("mm","entries"),"artefact permission",occurrence())
    one("extra-existing-label","G2",["labels","origins"],labels+[[5,0,1,"x","y"]],
        "observer label count",occurrence())
    one("extra-entry-label","G2",["labels","origins"],labels+[[5,0,None,"x","y"]],
        "observer label count",dict(block=0,instruction=0))
    one("extra-partial-label","G2",["labels","origins"],labels+[[5,1]],
        "observer label count",dict(block=1))
    one("extra-partial-visit","G2",["mean","reached_sites"],data["visited"]+[[1]],
        "source visit sequence",dict(block=1))
    one("extra-existing-visit","G2",["mean","reached_sites"],data["visited"]+[[0,1,1]],
        "source visit sequence",occurrence())
    one("missing-mean-entry","G2",["mean"],{k:v for k,v in data["mean"].items() if k!="entry"},
        "missing field entry",dict(block=0))
    return result, expected


def run(args):
    out=args.out.resolve()
    if ROOT.resolve() not in out.parents:
        raise ValueError("choose fresh native scratch below C:/LoomBuild/codex")
    out.mkdir(parents=True, exist_ok=False)
    cases, expected=vectors(args.interfaces, args.forms)
    if len(cases)!=len(expected) or not cases:
        raise ValueError("missing or duplicate direct selection")
    inputs=out/"vectors.json"
    inputs.write_text(json.dumps(cases),encoding="utf-8")
    core=bootstrap()
    journal=[]
    env=core.private_environment(out)
    sources=[p for p in SOURCES if p.name not in ("m1_check.ml","m1_lowering_declarations.ml")]+[HERE/"location_probe.ml"]
    report={"jobs":1,"journal":journal,"sources":{},"vectors":core.sha(inputs),"selected":len(cases)}
    try:
        with core.slots(("build",),journal):
            for p in sources:
                dest=out/p.name
                dest.write_bytes(p.read_bytes())
                report["sources"][p.name]=core.sha(dest)
            exe=out/"location-probe.exe"
            flags="+a-4-40-42-70"
            build=core.launch([core.OCAMLOPT,"-w",flags,"-warn-error",flags,*[p.name for p in sources],
                               "-o",exe],out,env,journal)
            if build["exit_code"]:
                raise ValueError(build["stderr"])
            report["executable"]=core.sha(exe)
        with core.slots(("build","run"),journal):
            actual=core.launch([exe,inputs,args.runtime.resolve()],out,env,journal)
            if actual["exit_code"] or actual["stderr"]:
                raise ValueError(actual["stderr"])
        rows=[json.loads(line) for line in actual["stdout"].splitlines()]
        if [row["test"] for row in rows]!=list(expected):
            raise ValueError("direct selection mismatch")
        for row in rows:
            gate,reason,where=expected[row["test"]]
            result=row["outcome"]
            if reason is None:
                ok=result=={"result":"PASS"}
            else:
                ok=(result["first_failed"],result["invariant"],result["where"])==(gate,reason,where)
            if not ok:
                raise ValueError(f"{row}, expected {(gate,reason,where)}")
        report["checked"]=rows
        print(f"Matched {len(rows)} direct gate outcomes and locations.")
    finally:
        (out/"report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("out","forms","interfaces","runtime"):
        parser.add_argument("--"+key,type=Path,required=True)
    run(parser.parse_args())
