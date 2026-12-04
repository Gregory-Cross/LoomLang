"""Native G2 tests on actual lowering sidecars, independent of the lowerer implementation."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from build_checker import ROOT, bootstrap


def bind(raw):
    return {"bytes":len(raw), "sha256":hashlib.sha256(raw).hexdigest()}


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def run(args):
    out = args.out.resolve()
    check(ROOT.resolve() in out.parents, "fresh native scratch must be below C:/LoomBuild/codex")
    out.mkdir(parents=True, exist_ok=False)
    root = args.lowerer.resolve() / "forms/P1"
    normal = {name: (root/name).read_bytes() for name in ("declarations.json","receipt.json","form.json")}
    original = json.loads(normal["declarations.json"])
    header = args.runtime.resolve().with_name("m1_runtime.h")
    local = {"block":0,"instruction":1,"site":0}
    key = "runtime_entries"

    def entry(index=None, symbol=None, at=None, **extra):
        where = {"field":key, **(at or {}), **extra}
        if index is not None:
            where["entry"]=index
        if symbol is not None:
            where["symbol"]=symbol
        return where

    plans = []
    def add(name, why=None, where=None, **values):
        plans.append(dict(name=name, why=why, where=where, **values))
    def change(name, path, value, why, where):
        add(name,why,where,decl=(path,value))

    add("F-good", fixture="D-good")
    add("F-planted","unknown declared runtime entry",entry(3,"m1_locax",local,missing_symbol="m1_local"),
        fixture="D-planted")
    names=original[key]
    check(names[3]=="m1_local", "P1 baseline")
    change("unknown",[key],[*names,"m1_unlisted"],"unknown declared runtime entry",entry(len(names),"m1_unlisted"))
    change("unused",[key],[*names,"m1_call"],"runtime entry outside form requirements",entry(len(names),"m1_call"))
    change("missing",[key],[n for n in names if n!="m1_local"],"missing required runtime entry",entry(symbol="m1_local",at=local))
    change("duplicate",[key],[*names,"m1_local"],"duplicate declared runtime entry",entry(len(names),"m1_local",local))
    change("non-name",[key,3],{"name":"m1_local"},"expected a string",entry(3))
    add("permuted",decl=([key],list(reversed(names))))
    add("wrong-signature","runtime entry signature",entry(3,"m1_local",local),header="signature")
    add("unbound-typedef","private runtime header edition",dict(field="runtime_header"),header="typedef")
    change("header-digest",["runtime_header","sha256"],"0"*64,"lowering runtime_header",dict(field="runtime_header"))
    change("interface-digest",["runtime_interface","sha256"],"0"*64,"lowering runtime_interface",dict(field="runtime_interface"))
    change("form-relation",["form","bytes"],1,"lowering form",dict(field="form"))
    change("profile",["profile"],"wrong","lowering profile",dict(field="profile"))
    change("case",["expected_case","batch"],"wrong","lowering expected_case",dict(field="expected_case"))
    change("subject",["subject"],"0"*64,"lowering subject",dict(field="subject"))
    change("declaration-edition",["format"],"next","lowering format",dict(field="format"))
    change("piece1-artifact",["piece_1_artifacts","Ma.json","bytes"],1,"lowering piece_1_artifacts",dict(field="piece_1_artifacts"))
    for field in ("meaning_guards_and_entries","artefact_guards_and_entries"):
        stripped = [v for v in original[field] if v[0]!="event:local-read"]
        change(field,[field],stripped,"lowering "+field,dict(field=field,**local))
    field="permitted_runtime_entries"
    change("category",[field],[v for v in original[field] if v!="local-read"],"lowering "+field,dict(field=field,**local))
    change("label",["occurrence_labels","origins",1,4],"bad","lowering occurrence_labels",dict(field="occurrence_labels",**local))
    change("site-label",["occurrence_labels","definitions",0,"sites",0],"swapped","lowering occurrence_labels",
           dict(field="occurrence_labels",**local))
    change("formal-label",["occurrence_labels","definitions",0,"parameters",0],"wrong","lowering occurrence_labels",
           dict(field="occurrence_labels",block=0,formal=0))
    change("entry-label",["occurrence_labels","definitions",0,"entry_site"],"other","lowering occurrence_labels",
           dict(field="occurrence_labels",block=0,instruction=0))
    for k in ("root_requests","use_once_made","use_once_consumed"):
        change(k,["inventories",k],["extra"],"inventories "+k,dict(field="inventories."+k))
    for field in ("declarations","piece_1_receipt","piece_1_interface","piece_1_index","form"):
        add("receipt-"+field,"lowering_receipt "+field,dict(field="lowering_receipt."+field),
            receipt=([field,"sha256"],"0"*64))
    add("lowerer-claimed-clearance","lowering_receipt checker",dict(field="lowering_receipt.checker"),
        receipt=(["checker","G2"],"PASS"))
    add("wrong-predecessor","lowering_receipt previous_checks",dict(field="lowering_receipt.previous_checks"),
        receipt=(["previous_checks"],[]))
    add("absent-receipt","required input unavailable: lowering_receipt",dict(field="lowering_receipt"),omit="receipt.json")
    add("absent-declarations","required input unavailable: lowering_declarations",dict(field="lowering_declarations"),omit="declarations.json")

    def replace(doc, mutation):
        path,value=mutation
        for part in path[:-1]:
            doc=doc[part]
        doc[path[-1]]=value

    core=bootstrap()
    journal,results=[],[]
    report={"selected":len(plans),"executable":core.sha(args.exe),"journal":journal,"results":results}
    env=core.private_environment(out)
    try:
        with core.slots(("build","run"),journal):
            for plan in plans:
                name=plan["name"]
                case=out/name
                case.mkdir()
                use_header=header
                if "fixture" in plan and args.witness:
                    source=args.witness.resolve()/plan["fixture"]
                    check((source/"form.json").read_bytes()==normal["form.json"], "witness form")
                else:
                    source=case
                    decl=deepcopy(original)
                    lowering=json.loads(normal["receipt.json"])
                    if plan.get("fixture")=="D-planted":
                        decl[key][3]="m1_locax"
                    if "header" in plan:
                        raw=header.read_bytes()
                        before,after=(b"size_t slot",b"double slot") if plan["header"]=="signature" else (b"M1_WORK_CUT",b"M1_WORK_ALT")
                        check(raw.count(before)==1, "header preimage")
                        raw=raw.replace(before,after)
                        use_header=case/"m1_runtime.h"
                        use_header.write_bytes(raw)
                        decl["runtime_header"].update(bind(raw))
                    if "decl" in plan:
                        replace(decl,plan["decl"])
                    raw=wire(decl)
                    lowering["declarations"].update(bind(raw))
                    if "receipt" in plan:
                        replace(lowering,plan["receipt"])
                    for path,content in [("form.json",normal["form.json"]),("declarations.json",raw),("receipt.json",wire(lowering))]:
                        if path!=plan.get("omit"):
                            (case/path).write_bytes(content)
                receipt=case/"checked.json"
                argv=[args.exe.resolve(),"--expect",args.expect.resolve(),"--case","P1","--piece1",args.interfaces.resolve()/"P1",
                      "--runtime",args.runtime.resolve(),"--form",source/"form.json","--receipt",receipt]
                if use_header!=header:
                    argv+=["--runtime-header",use_header]
                proc=core.launch(argv,out,env,journal)
                expect_pass=plan["why"] is None
                check(proc["exit_code"]==int(not expect_pass) and not proc["stderr"],name+" "+proc["stderr"])
                response=json.loads(receipt.read_bytes())
                check(response["W"]==response["G1"]=="PASS" and not response["c_emitted"],name)
                if expect_pass:
                    check(response["G2"]=="PASS" and response["C"]=="CLEARED FOR PRINTING",name)
                else:
                    expected=("G2","FAIL","WITHHELD",plan["why"],plan["where"])
                    actual=tuple(response[k] for k in ("first_failed","G2","C","invariant","where"))
                    check(actual==expected,f"{name}: {actual} != {expected}")
                for field,filename in [("lowering_receipt","receipt.json"),("lowering_declarations","declarations.json")]:
                    if field in response["inputs"]:
                        check(response["inputs"][field]==bind((source/filename).read_bytes()),name+" bound "+field)
                    else:
                        check("omit" in plan,name+" missing "+field)
                results.append(dict(test=name,source=str(source),status=response["status"],invariant=response.get("invariant"),
                                    where=response.get("where"),receipt=bind(receipt.read_bytes())))
    finally:
        (out/"tests.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    check(len(results)==len({r["test"] for r in results})==len(plans)>0,"incomplete selection")
    print(f"PASS {len(results)} real lowerer-declaration controls")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("expect","interfaces","runtime","lowerer","out","exe"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--witness",type=Path,help="use exact D-good and D-planted directories")
    run(parser.parse_args())
