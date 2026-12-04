"""Print one independently cleared M1 form into a fresh Windows output directory."""
import argparse
import json
import os
from pathlib import Path
import sys
import tempfile

from m1_correspondence import verify
from m1_emit import emit
from m1_ranges import annotate
from m1_inputs import EDITIONS, Refusal, at, canonical, load_request


def continuations(form, mapping):
    rows = {(r["definition"],r["instruction"]):r for r in mapping["instructions"]}
    for d, arity, body, exit_op in form["defs"]:
        live = []
        for i, cmd in enumerate(body):
            op = cmd[0]
            row = rows[d,i]
            edge = {"active_definition":d, "acquired_before":list(live)}
            if op == "enter":
                edge["M1_OK"] = "Use the published root frame. Borrow its one slot and enter the selected body."
                edge["M1_WORK_CUT"] = "No root frame or result acquired. Project null after unwind."
            else:
                target = "d"+str(d)+"_t"+str(cmd[1])
                edge["destination"] = target
                if op == "call":
                    edge["borrows"] = [live[0],live[1]]
                    edge["M1_OK"] = ("Dispatch to the selected callee with the published frame. On its successful move, "
                                     "the destination owns the returned cell. Leave the callee before dropping its arguments.")
                    edge["M1_WORK_CUT"] = "No callee result. End live borrows, release acquired arguments last-to-first, unwind and project null."
                else:
                    edge["M1_OK"] = "Verify that the initially empty destination now owns the paid read. Continue to the next instruction."
                    edge["M1_WORK_CUT"] = "Destination stays empty. Unwind the acquired prefix and project null once."
                edge["cleanup_reverse_prefix"] = list(reversed(live))
                live.append(target)
            edge["fatal"] = "Retain the first INVALID, INCOMPLETE or INJECTED diagnostic. Unwind acquired cells and frames, omit projection, close the run."
            row["continuations"] = edge
        rows[d,len(body)]["continuations"] = {
            "active_definition":d, "acquired_before":live, "source":"d"+str(d)+"_t"+str(exit_op[1]),
            "M1_OK":"Move the exact owner once into a distinct empty result cell. The frame ends its borrows on leave.",
            "fatal":"Preserve the first diagnostic and unwind the actual remaining owners in reverse order.",
            "release_order":list(reversed(live))}
    mapping["shared_continuations"] = {
        "open_admit":{"open_OK":"own a non-null run", "admit_OK":"attempt entry",
                      "M1_REPORT":"already reported, go directly to teardown",
                      "fatal":"save the borrowed diagnostic and close any non-null run"},
        "leave_frame":{"propagate":["M1_OK","M1_WORK_CUT","first fatal"],"effect":"frame pointer cleared before dropping borrows"},
        "release_owner":{"propagate":["M1_OK","M1_WORK_CUT","M1_DONE","first fatal"],"effect":"registered owner cell cleared, even when status is unchanged"},
        "project":{"after_unwind":"project the retained result on success or null on a cut", "success":"M1_DONE",
                   "after_projection":"release the retained result, preserving M1_DONE"},
        "teardown":{"borrowed_inputs":["image","decoded offer","record sink"],"last_use":"m1_close",
                    "effect":"close each non-null run exactly once, after consuming the borrowed diagnostic"}}


def publication(checked):
    source, mapping = emit(checked.form, checked.labels, checked.profile, [row["name"] for row in checked.rows])
    verify(checked, source, mapping)
    continuations(checked.form, mapping)
    annotate(mapping, checked.form, source)
    mapping["artifacts"] = {"program.c":at("program.c", source), "m1_runtime.h":at("m1_runtime.h",checked.header)}
    mapping["header_include"] = {"text":'#include "m1_runtime.h"', "required":mapping["artifacts"]["m1_runtime.h"]}
    mapping["runtime_provider"] = {"edition":checked.editions["runtime"],"patch":checked.inputs["required_runtime_patch"],
                                  "definitions_and_relocations":"pending integrated build"}
    mapping["runtime_units"] = []
    for unit in ("m1_nat.c","m1_admission.c","m1_runtime.c","m1_records.c","m1_dev.c"):
        path = "compiler/m1/runtime/"+unit
        mapping["runtime_units"].append({"role":"development-only" if unit=="m1_dev.c" else "regular",
            "path":path, **checked.runtime_members[path]})
    mapping["driver_contract"] = {
        "entry":mapping["entry_wrapper"]["symbol"],"input":"decoded immutable m1_offer and binary FILE sink",
        "launcher":"derive the complete canonical subject from original D before transforming its top-level program",
        "wire_reader":"validate singleton M1-offer-1, context.program, exact naturals, presence, empty declarations, UTF-8 and framing",
        "lifetime":"reader-owned decoded offer and stream stay live through close",
        "development":"M1_DEVELOPMENT and m1_dev.c use a separate audit sink",
        "launcher_reader_provider_receipts":"required at integration"}
    outputs = {"program.c":source,"m1_runtime.h":checked.header,"source-map.json":canonical(mapping)}
    roles = {"program.c":"translation-unit-and-image-tables","m1_runtime.h":"runtime-header","source-map.json":"source-correspondence"}
    receipt = {"format":"M1-print-receipt-1","status":"PRINTED","case":checked.case,"subject":checked.form["subject"],
               "checker_receipt":checked.checker_receipt,"editions":checked.editions,"inputs":checked.inputs,
               "declared_runtime_entries":checked.rows,"c_emitted":True,
               "outputs":[{"role":roles[name],**at(name,buf)} for name,buf in outputs.items()]}
    return outputs,receipt


def publish(destination, outputs, receipt):
    if os.path.lexists(destination):
        raise Refusal("destination","fresh",str(destination))
    # Windows rename refuses an occupied destination. It publishes the complete directory in one operation.
    stage = Path(tempfile.mkdtemp(dir=destination.parent,prefix=".m1-print-"))
    created = []
    try:
        for name,contents in [*outputs.items(), ("print-receipt.json",canonical(receipt))]:
            member = stage/name
            with member.open("xb") as handle:
                created.append(member)
                handle.write(contents)
        os.rename(stage,destination)
    except BaseException:
        for member in reversed(created):
            member.unlink()
        stage.rmdir()
        raise


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case",required=True)
    for name in (*EDITIONS,"receipt","runtime-directory","out"):
        parser.add_argument("--"+name,type=Path,required=True)
    options=parser.parse_args(argv)
    try:
        if os.path.lexists(options.out):
            raise Refusal("destination","fresh",str(options.out))
        roots={role:getattr(options,role) for role in EDITIONS}
        checked=load_request(options.case,roots,options.receipt,options.runtime_directory)
        outputs,receipt=publication(checked)
        publish(options.out,outputs,receipt)
        print(json.dumps({"status":"PRINTED","case":options.case,"receipt":str(options.out/"print-receipt.json")}))
        return 0
    except Refusal as exc:
        details=exc.detail
    except (OSError, ValueError, KeyError, IndexError, UnicodeError) as exc:
        details={"role":"print","observed":str(exc)}
    print(json.dumps({"status":"REFUSED","case":options.case,"stage":"Print","c_emitted":False,"detail":details}))
    return 1


if __name__=="__main__":
    sys.exit(main())
