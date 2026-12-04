"""Directed negative controls. Mutated final bytes are comparison inputs, never launch inputs."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from image import check_coordinate, PE, GateError, agree, blob, checked_file, digest, read_json, require
from machine import compare, coverage, read_plan, write_record
from assembly import att, dump_rows
from wire import binding, m1_offer


def passive(case, plan, baseline, disassembly, work):
    image = checked_file(plan["image"])
    pe = PE(image)
    data = bytearray(image)
    edits = {"passive-data": ("m1_word", 0, 5, 4), "passive-data-later": ("m1_word", 2, 0, 1),
             "passive-operand": ("m1_add", 1, 0xc8, 0xd0), "passive-operand-later": ("m1_add", 3, 2, 1)}
    name, edit_index, old, new = edits[case]
    at = pe.exports()[name]+edit_index
    offset = pe.offset(at, 1)
    agree(data[offset], old, "directed preimage")
    data[offset] = new
    require(sum(a != b for a, b in zip(image, data)) == 1, "single substituted comparison byte")
    dump = blob(disassembly, 8_000_000)
    agree(digest(dump), baseline["dump_sha256"], "baseline disassembly binding")
    initial = compare(plan, image, dump)
    agree(initial["status"], "MATCH", "unchanged positive")
    fixed = [{"symbol": x["object"]["path"], "object": x["object"], "assembly": x["assembly"]} for x in initial["preserved"]]
    item = {"case": case, "symbol": name, "rva": at, "file_offset": offset, "bytes": [old, new],
          "unchanged": fixed, "map": initial["map"], "coff_fixups": initial["coff_fixups"],
          "base_relocations": initial["base_relocations"], "positive": binding(image),
          "passive_copy": binding(data), "positive_dump": binding(dump), "child_created": False}
    if case.startswith("passive-operand"):
        # Independent decoder reads the changed copy only. There is no execution path from this file.
        inert = work/"comparison-input.bin"
        inert.write_bytes(data)
        output = work/"comparison-disassembly.txt"
        for t in plan["decoder_tools"]:
            checked_file(t)
        args = [plan["decoder_tools"][0]["path"], "/nologo", "/disasm:bytes", "/out:"+str(output), str(inert)]
        cp = subprocess.run(args, cwd=work, env=plan["decoder_environment"], capture_output=True, timeout=30)
        agree(cp.returncode, 0, "passive decoder status")
        dump = blob(output, 8_000_000)
        item.update(decoder_argv=args, changed_dump=binding(dump))
    try:
        compare(plan, bytes(data), dump)
    except GateError as err:
        r = err.record
        agree(r["status"], "MISMATCH", "passive control disposition")
        group = next(g for g in initial["instructions_and_data"] if g["symbol"] == name)
        lo, hi = group["rva"], group["end"]
        index = pe.offset(lo, hi-lo)
        before, after = image[index:index+hi-lo], data[index:index+hi-lo]
        deltas = [j for j, (a, b) in enumerate(zip(before, after)) if a != b]
        agree(len(deltas), 1, "independent named-range difference count")
        j = deltas[0]
        check_coordinate(r["file_offset"], index+j, "independent file coordinate")
        check_coordinate([r["section"], r["range_start_rva"], r["rva"], r["offset"], r["expected_byte"], r["actual_byte"]],
              [group["section"], lo, lo+j, j, before[j], after[j]], "independent first differing byte")
        if case.startswith("passive-data"):
            check_coordinate([r["check"], r["expected"], r["actual"]], ["range byte", before[j], after[j]], "data byte refusal")
        else:
            expected = (("mov", 32, ("reg", "eax"), ("reg", "ecx")) if case == "passive-operand"
                        else ("add", 32, ("reg", "eax"), ("mem", "rdx", 0)))
            actual = ((*expected[:3], ("reg", "edx")) if case == "passive-operand"
                      else (*expected[:3], ("mem", "rcx", 0)))
            check_coordinate([r["check"], r["field"], r["expected"], r["actual"]],
                  ["instruction/operand", 3, expected, actual], "saved and decoded operand")
        item["independent_local_offset"] = j
        return {**item, "status": "CONTROL CAUGHT", "observed": r}
    raise GateError("MISMATCH", "passive mutation escaped", case=case)


def wrong_selection(case, plan, static, observed_plan_digest, work, disassembly):
    from launcher import locked_image, run
    variant = deepcopy(plan)
    if case == "wrong-disk":
        # Pin a real, different source digest as the purported executable identity.
        variant["image"]["sha256"] = plan["system_modules"]["kernel32.dll"]["sha256"]
        try:
            with locked_image(variant["image"]):
                pass
        except GateError as err:
            agree([err.record["status"], err.record["check"], err.record["actual"], err.record["expected"]],
                  ["MISMATCH", "pinned executable SHA-256", plan["image"]["sha256"], variant["image"]["sha256"]],
                  "wrong disk identity field")
            return {"status": "CONTROL CAUGHT", "case": case, "observed": err.record, "input_released": False, "child_created": False}
        raise GateError("MISMATCH", "wrong disk admitted")
    # Independently bind the incorrect *module* selection to valid bytes of the other DLL.
    # The genuine PE, imports, symbols and code are unchanged. Only this control may sign the bad selection.
    variant["system_modules"]["kernel32.dll"] = plan["system_modules"]["kernelbase.dll"]
    selected = work/"wrong-selection.json"
    write_record(selected, variant)
    vsha = digest(blob(selected))
    saved_dump = blob(disassembly, 8_000_000)
    agree(digest(saved_dump), static["dump_sha256"], "wrong-selection fixed disassembly")
    wrong = compare(variant, checked_file(variant["image"]), saved_dump)
    wrong["plan_sha256"] = vsha
    comparison = work/"wrong-selection-comparison.json"
    write_record(comparison, wrong)
    b = blob(comparison)
    v = read_plan(selected, vsha)
    receipt = read_json(b)
    agree(receipt["plan_sha256"], vsha, "control selection binding")
    evidence = run(v, receipt, b"2", "fixture", work/"child")
    agree(evidence["status"], "MISMATCH", "wrong dependency disposition")
    agree(evidence["check"], "module path", "wrong mapped module diagnostic")
    from mapped import norm
    agree([evidence["module"], evidence["expected"], evidence["actual"]],
          ["kernel32.dll", norm(variant["system_modules"]["kernel32.dll"]["path"]),
           norm(plan["system_modules"]["kernel32.dll"]["path"])], "wrong loaded dependency identified")
    agree(evidence["input_released"], False, "refusal before input")
    agree(evidence["events"], ["spawn", "trusted-ready-stdin-withheld"], "refusal before semantic entry")
    agree([evidence["stdout"]["bytes"], evidence["stderr"]["bytes"]], [0, 0], "rejected child emitted output")
    return {"status": "CONTROL CAUGHT", "case": case, "baseline_plan": observed_plan_digest, "control_plan": vsha,
            "control_comparison": digest(b), "observed": evidence}


def refusal_controls(plan, baseline, disassembly):
    pe = PE(checked_file(plan["image"]))
    dump = blob(disassembly, 8_000_000)
    agree(digest(dump), baseline["dump_sha256"], "disassembly binding")
    group = next(g for g in baseline["instructions_and_data"] if g["symbol"] == "m1_program")
    end = group["items"][-1]["rva"]
    address = ("%016X:"%(pe.base+end)).encode("ascii")
    lines = dump.splitlines(keepends=True)
    select = [line for line in lines if line.lstrip().startswith(address)]
    agree(len(select), 1, "one removed terminal instruction")
    missing = b"".join(line for line in lines if line != select[0])
    rows = dump_rows(dump, pe.base)
    parts = baseline["preserved"][0]["parts"]
    groups = baseline["instructions_and_data"]
    cases = [
        ("missing final instruction", "INCOMPLETE", "unconsumed instruction boundary", lambda: compare(plan, pe.data, missing)),
        ("overlapping declared ranges", "INCOMPLETE", "overlapping or out-of-object range",
         lambda: coverage(pe, rows, groups+[group], parts)),
        ("unknown opcode", "INCOMPLETE", "unsupported saved opcode", lambda: att("bswapl", "%eax", {})),
        ("decoder resource bound", "CAPPED", "decoder lines", lambda: dump_rows(bytes([10])*200001, pe.base)),
    ]
    observed = []
    for name, status, check, work in cases:
        try:
            work()
        except GateError as err:
            agree([err.record["status"], err.record["check"]], [status, check], "directed refusal", case=name)
            locations = {"missing final instruction": {"rva": end, "offset": end-group["rva"], "symbol": "m1_program"},
                         "overlapping declared ranges": {"rva": group["rva"], "section": ".text"},
                         "unknown opcode": {"opcode": "bswapl"}, "decoder resource bound": {"actual": 200001, "limit": 200000}}
            for key, val in locations[name].items():
                check_coordinate(err.record[key], val, "directed refusal coordinate", case=name, field=key)
            observed.append({"case": name, "observed": err.record})
        else:
            raise GateError("MISMATCH", "required refusal missing", case=name)
    return {"status": "CONTROL CAUGHT", "case": "refusals", "cases": observed}


def wire_control(pos_root):
    directory = pos_root.resolve(strict=True)
    original = blob(directory/"frozen/B2-T05.json")
    subject = blob(directory/"subjects/P1/subject.json")
    actual, record = m1_offer(original, subject, "ordinary")
    frozen = blob(directory/"wire/T05-ordinary.stdin.json")
    agree(actual.hex(), frozen.hex(), "T05 native wire exact bytes")
    cases = []
    parsed = read_json(original)
    changed = deepcopy(parsed)
    changed["program"]["entry"] += "-changed"
    fractional = deepcopy(parsed)
    fractional["grant"]["W"] = 0.5
    encode = lambda value: json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    for case, d, reason, coordinate, location in [
            ("duplicate", b'{"batch":'+encode(parsed["batch"])+b','+original[1:], "duplicate JSON member", "member", "batch"),
            ("reserved", encode({**parsed, "observer": "ordinary"}), "reserved original input field", "field", "/observer"),
            ("changed-program", encode(changed), "document/image program", "field", "/program/entry"),
            ("non-natural", encode(fractional), "unsupported non-integral JSON number", "field", "/grant/W")]:
        try:
            m1_offer(d, subject, "ordinary")
        except GateError as err:
            expected_status = "MISMATCH" if case == "changed-program" else "INCOMPLETE"
            check_coordinate([err.record["status"], err.record["check"], err.record[coordinate]],
                  [expected_status, reason, location], "transport refusal location", case=case)
            cases.append({"case": case, "observed": err.record})
        else:
            raise GateError("MISMATCH", "bad transport accepted", case=case)
    roster = read_json(blob(directory/"PURCHASES.json", 8_000_000))
    keys = set()
    rows = []
    def read_input(item):
        parts = Path(item["path"]).parts
        require(parts and parts[0] == "piece-0" and ".." not in parts, "bound piece-zero input path")
        raw = blob(directory.joinpath(*parts[1:]), 8_000_000)
        agree(binding(raw), {k: item[k] for k in ("bytes", "sha256")}, "roster input identity", path=item["path"])
        return raw
    agree(len(roster["acceptance"]), 56, "acceptance wire selections")
    agree(len(roster["separate_controls"]), 1, "side-control wire selection")
    for purchase in roster["acceptance"]+roster["separate_controls"]:
        label = purchase["label"]
        require(label not in keys, "duplicate wire selection", label=label)
        keys.add(label)
        doc = read_input(purchase["original_document"])
        source = read_input(purchase["subject"])
        native, bindings = m1_offer(doc, source, purchase["observer"])
        agree(binding(native), purchase["native_stdin"], "roster native stdin", label=label)
        rows.append({"label": label, **bindings})
    return {"status": "CONTROL MATCH", "case": "wire", "native": record, "frozen": binding(frozen),
            "roster": rows, "negatives": cases}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("case", choices=["passive-data", "passive-operand", "passive-data-later", "passive-operand-later", "wrong-disk", "wrong-import", "wire", "refusals"])
    p.add_argument("plan", type=Path)
    p.add_argument("plan_sha256")
    p.add_argument("comparison", type=Path)
    p.add_argument("comparison_sha256")
    p.add_argument("disassembly", type=Path)
    p.add_argument("new_workdir", type=Path)
    p.add_argument("--piece-zero", type=Path)
    a = p.parse_args()
    work = a.new_workdir.resolve()
    work.mkdir(exist_ok=False, parents=True)
    try:
        plan = read_plan(a.plan, a.plan_sha256)
        raw = blob(a.comparison, 8_000_000)
        agree(digest(raw), a.comparison_sha256, "positive comparison binding")
        rec = read_json(raw)
        agree(rec["plan_sha256"], a.plan_sha256, "positive plan binding")
        agree(rec["status"], "MATCH", "positive status")
        if a.case.startswith("passive-"):
            result = passive(a.case, plan, rec, a.disassembly, work)
        elif a.case == "refusals":
            result = refusal_controls(plan, rec, a.disassembly)
        elif a.case == "wire":
            require(a.piece_zero is not None, "piece-zero fixture directory")
            result = wire_control(a.piece_zero)
        else:
            result = wrong_selection(a.case, plan, rec, a.plan_sha256, work, a.disassembly)
    except GateError as err:
        result = err.record
    write_record(a.new_workdir/"control.json", result)
    print(result["status"], result.get("check", a.case))
    raise SystemExit(0 if result["status"].startswith("CONTROL ") else 1)
