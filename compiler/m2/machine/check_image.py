"""G2 static comparison entry point. Independent selection is external."""
import argparse
from bisect import bisect_right
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
READER = HERE / "reader"
sys.path[:0] = [str(READER), str(HERE), str(HERE.parents[1] / "m1/machine")]
import sized_read  # before anything from image or machine
import production_assembly
if Path(production_assembly.__file__).resolve() != READER / "production_assembly.py":
    raise ImportError("G2 requires its M2 production assembly reader")
from image import GateError, agree, checked_file, digest, require
from machine import read_plan, decode, write_record
from production_profile import edition


# M2, A-1a F3. production.py requires every function to be planned as code
# and every key to be a label. The keys must equal the named labels exactly.
def planned_labels(plan, record):
    owned = record.get("owned_assembly")
    require(isinstance(owned, dict) and owned, "owned assembly label inventory")
    for owner, unit in owned.items():
        planned = plan["objects"][owner]["symbols"]
        for name, rva in unit["named_labels"].items():
            if name not in unit["functions"]:
                require(name in planned, "unplanned owned data label", unit=owner, symbol=name, rva=rva)
        for name in planned:
            require(name in unit["named_labels"], "planned compiler-local label", unit=owner, symbol=name)


GENERATED = re.compile(r"root|definition_\d+")


# M2, B4a and B4b. No M2 image has a frame at the stack probe boundary. An A-1
# plan also names the frame of each generated function and of the fill. The
# manifest check regenerates the units from those same numbers, so a wrong one
# that plan and manifest share can pass it. Compare them with the frames the
# reader took from the image.
def planned_frames(plan, manifest, record):
    from a1_bundle import PROBE_BOUNDARY
    owned = record["owned_assembly"]
    for owner, unit in owned.items():
        for name, size in unit["frames"].items():
            require(size < PROBE_BOUNDARY, "owned frame reaches stack probe boundary",
                    unit=owner, symbol=name, actual=size, limit=PROBE_BOUNDARY)
    if "a1" not in plan:
        return
    frames = owned["program.o"]["frames"]

    def planned(name, size):
        where = dict(unit="program.o", symbol=name)
        require(name in frames, "planned frame is absent", actual=None, expected=size, **where)
        agree(frames[name], size, "planned frame", **where)

    for name, size in manifest["frames"].items():
        planned(name, size)
    for name, size in frames.items():
        require(not GENERATED.fullmatch(name) or name in manifest["frames"], "unplanned generated function",
                unit="program.o", symbol=name, actual=size, expected=None)
    if plan["a1"]["mode"] == "development":
        planned("fill", manifest["S_fill"])
    else:
        where = dict(unit="program.o", symbol="fill")
        require("fill" not in frames, "production unit has a fill", actual=frames.get("fill"), expected=0, **where)
        agree(manifest["S_fill"], 0, "production fill frame", **where)


# M2, B4b. The manifest's B and calls follow the program. Take both again from
# the image: its own frames, and its own calls between generated functions in
# code order. Equal bounds can hide a changed call, so compare each list too.
def planned_bound(plan, manifest, record):
    if "a1" not in plan:
        return
    from a1_bundle import stack_bound
    unit = record["owned_assembly"]["program.o"]
    spans = {name: span for name, span in unit["functions"].items() if GENERATED.fullmatch(name)}
    names = {start: name for name, (start, _) in spans.items()}
    starts = sorted(names)
    called = {name: [] for name in spans}
    for edge in sorted(unit["control_edges"], key=lambda edge: edge["rva"]):
        if edge["operation"] == "call" and edge["target_rva"] in names:
            at = bisect_right(starts, edge["rva"])
            caller = names[starts[at - 1]] if at else None
            if caller and edge["rva"] < spans[caller][1]:
                called[caller].append(names[edge["target_rva"]])
    agree(stack_bound(unit["frames"], called), manifest["B"], "planned stack bound", unit="program.o", symbol="root")
    for name in sorted(called.keys() | manifest["calls"].keys()):
        agree(called.get(name), manifest["calls"].get(name), "planned calls", unit="program.o", symbol=name)


# M2, A-1c. AMD64-O8-BACK. A self tail call is one direct jump back to the body
# head of the same function: after the whole entry sequence, before the first
# helper of the body. The frame stays and nothing of the entry runs again. The
# reader has matched the assembly, and so each label, with the image's bytes.
# No generated function has another unconditional jump backwards. formals gives
# the number of parameters of each definition, from the program.
def planned_jumps(plan, manifest, record, assembly, formals):
    if "a1" not in plan:
        return
    unit = record["owned_assembly"]["program.o"]
    helpers = {rva: name for owner in ("program.o", "m1_runtime.o")
               for name, (rva, _) in record["owned_assembly"][owner]["functions"].items()}
    for name, (start, end) in sorted(unit["functions"].items()):
        if not GENERATED.fullmatch(name):
            continue
        where = dict(unit="program.o", symbol=name)
        edges = sorted((e for e in unit["control_edges"] if start <= e["rva"] < end), key=lambda e: e["rva"])
        back = [e for e in edges if e["operation"] == "jmp" and e["target_rva"] <= e["rva"]]
        agree(len(back), int(name in manifest["jumps"]), "planned jumps", **where)
        if not back:
            continue
        head = back[0]["target_rva"]
        before = [helpers.get(e["target_rva"]) for e in edges if e["operation"] == "call" and e["rva"] < head]
        after = [helpers.get(e["target_rva"]) for e in edges if e["operation"] == "call" and e["rva"] >= head]
        entry = ["a1_step"] if name == "root" else ["a1_receive"] * formals[name] + ["a1_close"]
        agree(before, entry, "entry sequence before the jump head", **where)
        require(after[:1] in (["a1_step"], ["a1_open"]), "first helper at the jump head", actual=after[:1], **where)
        last = [helpers.get(e["target_rva"]) for e in edges if e["operation"] == "call" and e["rva"] < back[0]["rva"]][-1]
        agree(last, "a1_jump", "transfer before the jump", **where)
        # The head is the first instruction after the entry, but for GCC's one nop.
        lines = [line.strip() for line in assembly.splitlines()]
        lines = lines[lines.index(name + ":"):]
        lines = lines[:lines.index(".seh_endproc")]
        at = {line[:-1]: i for i, line in enumerate(lines) if line.endswith(":")}
        jumps = [(i, line.split()[1]) for i, line in enumerate(lines) if line.startswith("jmp")]
        jumps = [(i, label) for i, label in jumps if at[label] < i]
        require(len(jumps) == 1, "one backward jump in the assembly", **where)
        i = at[jumps[0][1]] - 1
        if lines[i] == "nop":
            i -= 1
        closing = lines[i].split()
        require(closing[0] == "jne" if name == "root" else closing == ["call", "a1_close"],
                "instruction before the jump head", actual=lines[i], **where)


# M2, B4b, ERRATUM-24. The generated frames, the fill and an assumed margin fit
# the stack that the image reserves. The reader has compared the reserve with
# the link map. This is no measured capacity: the margin is an assumption, and
# the bound holds for the depth limit that the manifest names.
def planned_reserve(plan, manifest, record):
    if "a1" not in plan:
        return None
    from a1_bundle import STACK_MARGIN
    rows = [row for row in record["ranges"] if row.get("field") == "SizeOfStackReserve"]
    require(len(rows) == 1 and rows[0]["class"] == "compared", "stack reserve row")
    stack = dict(R=rows[0]["actual"], M=STACK_MARGIN, B=manifest["B"], S_fill=manifest["S_fill"])
    require(stack["B"] + stack["S_fill"] + stack["M"] <= stack["R"], "stack reserve", **stack)
    return stack


# M2, B4a. Two checks of one plan give the same content digest. No gate reads it.
def content(record):
    omitted = ["content", "decoder_invocation"]
    # Read the JSON back first, so the digest can be taken again from the file.
    kept = json.loads(json.dumps({k: v for k, v in record.items() if k not in omitted}, allow_nan=False))
    text = json.dumps(kept, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return {"sha256": digest(text.encode("ascii")), "omitted": omitted}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("plan_sha256")
    parser.add_argument("new_workdir", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    try:
        plan = read_plan(args.plan, args.plan_sha256)
        manifest = edition(plan)
        result = decode(plan, args.new_workdir.resolve())
        planned_labels(plan, result)
        planned_frames(plan, manifest, result)
        planned_bound(plan, manifest, result)
        if "a1" in plan:
            from a1_bundle import formals
            outputs = json.loads(checked_file(plan["build"]))["outputs"]
            planned_jumps(plan, manifest, result, checked_file(outputs["program.s"]).decode("utf-8"),
                          formals(checked_file(plan["a1"]["source"])))
        stack = planned_reserve(plan, manifest, result)
        result["source_set"] = manifest
        if stack:
            result["stack"] = stack
    except GateError as error:
        result = error.record
    except Exception as error:
        result = {"status": "INCOMPLETE", "check": str(error)}
    result["plan_sha256"] = args.plan_sha256
    result["content"] = content(result)
    write_record(args.receipt, result)
    return 0 if result["status"] == "MATCH" else 1


if __name__ == "__main__":
    sys.exit(main())
