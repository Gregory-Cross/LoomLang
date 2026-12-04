"""Replay the assembly-to-image comparison from independently supplied plan bytes."""
import argparse
import json
import re
import subprocess
from pathlib import Path
from image import text_lines, COFF, PE, GateError, agree, blob, checked_file, difference_path, digest, read_json, require
from linkdata import FixtureMapChecks, data_inventory, file_layout, imported_members
from provenance import ARCHIVE, validate_build
from assembly import GroupComparison, assembly, compare_group, dump_rows, mismatch_bytes

MAX_TEXT = 8_000_000


def read_plan(path, approved):
    raw = blob(path, MAX_TEXT)
    agree(digest(raw), approved, "independent plan SHA-256")
    p = read_json(raw)
    agree(p["format"], "m1-machine-plan-1", "machine plan format")
    return p


def write_record(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, indent=2, allow_nan=False)
        f.write("\n")


def link_map(data, base, on_line=None):
    lines = text_lines(data, "utf-8", 200_000, "map lines")
    parts = []
    symbols = {}
    loads = []
    fills = []
    synthetic_seen = False
    for line in lines:
        path = None
        row = None
        if line.startswith("LOAD "):
            path = line[5:].strip()
            if path == "dll stuff":
                if synthetic_seen:
                    agree(2, 1, "unique GNU synthetic directory producer")
                synthetic_seen = True
            loads.append(path)
        m = re.fullmatch(r"\s+0x([0-9a-fA-F]+)\s+([A-Za-z_][A-Za-z_0-9]*)\s*", line)
        if m:
            rva = int(m[1], 16)-base
            if m[2] in symbols:
                agree(symbols[m[2]], rva, "conflicting map symbol", symbol=m[2])
            symbols[m[2]] = rva
        m = re.fullmatch(r"\s+(\.[^\s]+|\*fill\*)\s+0x(\w+)\s+0x(\w+)(?:\s+(.*?))?\s*", line)
        if m and int(m[3], 16):
            row = {"section": m[1], "rva": int(m[2], 16)-base, "size": int(m[3], 16), "owner": (m[4] or "").strip()}
            (fills if m[1] == "*fill*" else parts).append(row)
        if on_line is not None:
            on_line(line, path, row)
    return parts, symbols, loads, fills


def relocation_bytes(pe, coff, part, object_parts, symbols, base_fixups):
    sec = coff.sections[part["section"]]
    out = bytearray(sec["bytes"])
    receipt = []
    end = 0
    agree(len(out), part["size"], "object contribution size", section=part["section"])
    for off, kind, (target, idx, val) in sorted(sec["relocs"]):
        require(kind == 1 or 4 <= kind <= 9, "unsupported COFF relocation", kind=kind, rva=part["rva"]+off)
        w = 8 if kind == 1 else 4
        place = part["rva"]+off
        require(end <= off and off+w <= len(out), "overlapping or truncated COFF fixup", rva=place)
        end = off+w
        addend = int.from_bytes(out[off:end], "little", signed=True)
        if idx > 0:
            name = coff.names[idx]
            require(name in object_parts, "unmapped relocation target section", target=name)
            dest = object_parts[name]["rva"]+val
        else:
            require(idx == 0 and target in symbols, "unresolved relocation target", symbol=target)
            dest = symbols[target]
        if kind == 1:
            value = pe.base+dest+addend
            require(place in base_fixups, "missing DIR64 relocation", rva=place)
        else:
            value = dest+addend-(place+4+(kind-4))
        require(-(1<<(w*8-1)) <= value < ((1<<(8*w)) if kind == 1 else (1<<(8*w-1))), "COFF fixup overflow", rva=place)
        encoded = (value%(1<<(w*8))).to_bytes(w, "little")
        out[off:end] = encoded
        receipt.append({"rva": place, "width": w, "kind": kind, "symbol": target, "target_rva": dest,
                        "addend": addend, "value": value, "bytes": encoded.hex()})
    return bytes(out), receipt


def coverage(pe, rows, groups, parts):
    """Account for every byte of each owned object, including end padding."""
    evidence = []
    for sec, part in parts.items():
        at = part["rva"]
        end = at+part["size"]
        code = sec == ".text"
        members = sorted((g for g in groups if g["section"] == sec), key=lambda g:g["rva"])
        require(members, "unclassified owned section", section=sec)
        for g in members+[{"rva": end, "end": end}]:
            require(at <= g["rva"] <= g["end"] <= end, "overlapping or out-of-object range", section=sec, rva=g["rva"])
            if at < g["rva"]:
                pad = pe.read(at, g["rva"]-at)
                require(len(pad) <= 31, "unsupported object padding length", rva=at, size=len(pad))
                if code:
                    for address in range(at, g["rva"]):
                        require(address in rows and rows[address]["op"] == "nop" and rows[address]["bytes"] == b"\x90",
                                "undecoded code suffix or padding", rva=address)
                    mismatch_bytes(pad, b"\x90"*len(pad), sec, at, "code alignment", part["rva"])
                else:
                    mismatch_bytes(pad, bytes(len(pad)), sec, at, "data alignment", part["rva"])
                evidence.append({"rva": at, "bytes": pad.hex(), "kind": "alignment"})
            at = g["end"]
    return evidence


def classification(pe, rows, parts, fills, modules, archive, slots, members, symbols):
    table = []
    def classify(p):
        owner = p["owner"]
        rva = p["rva"]
        size = p["size"]
        if owner in modules:
            return {"class": modules[owner]["role"], "owner": owner}
        if p["section"] == "*fill*":
            at = rva
            while at < rva+size:
                require(at in rows and rows[at]["op"] == "nop", "unsupported executable linker fill", rva=at)
                raw = rows[at]["bytes"]
                mismatch_bytes(pe.read(at, len(raw)), raw, ".text", at, "linker NOP", rva)
                at += len(raw)
            agree(at, rva+size, "linker fill boundary", rva=rva)
            return {"class": "linker NOP fill"}
        m = re.fullmatch(r"(.+\.a)\(([A-Za-z_0-9.-]+)\)", owner)
        require(m and Path(m[1]).resolve() == archive, "unclassified executed contribution", owner=owner, rva=rva)
        member = m[2]
        require(member in members, "missing original thunk member", member=member, rva=rva)
        coff = members[member]
        text = coff.sections[".text"]
        require(size == len(text["bytes"]) == 8 and len(text["relocs"]) == 1,
                "unsupported import thunk layout", member=member, rva=rva)
        off, kind, (name, idx, value) = text["relocs"][0]
        require(off == 2 and kind == 4 and name.startswith("__imp_")
                and coff.names.get(idx) == ".idata$5" and coff.symbols.get(name) == (idx, value)
                and text["bytes"][:2] == bytes.fromhex("ff25") and text["bytes"][6:] == bytes.fromhex("9090"),
                "unsupported original thunk relocation", member=member, rva=rva+off)
        external = name[6:]
        require(name in symbols and coff.symbols.get(external) == (text["index"], 0)
                and symbols.get(external) == rva, "thunk symbol mapping", member=member, symbol=name, rva=rva)
        slot = symbols[name]
        require(slot in slots and slots[slot]["symbol"] == external, "member import selection",
                member=member, rva=slot, symbol=external)
        expected = bytearray(text["bytes"])
        addend = int.from_bytes(expected[off:off+4], "little", signed=True)
        require(addend == 0, "unsupported import thunk addend", member=member, rva=rva+off)
        expected[off:off+4] = (slot+addend-(rva+off+4)).to_bytes(4, "little", signed=True)
        mismatch_bytes(pe.read(rva, size), expected, ".text", rva, member)
        return {"class": "trusted import thunk", "archive_member": member, "iat": slot, "symbol": external,
                "original_relocation": {"symbol": name, "offset": off, "kind": kind, "addend": addend}}
    for sec in pe.sections:
        if not sec["flags"]&0x20000000:
            continue
        at = sec["rva"]
        end = at+sec["size"]
        entries = sorted((p for p in parts+fills if at <= p["rva"] < end), key=lambda p:p["rva"])
        for p in entries:
            agree(p["rva"], at, "executable coverage gap/overlap", section=sec["name"])
            entry = classify(p)
            table.append({**entry, "rva": at, "size": p["size"]})
            at += p["size"]
        agree(at, end, "unclassified executable suffix", section=sec["name"])
    return table


def compare(plan, image_bytes, disasm):
    pe = PE(image_bytes)
    try:
        return compare_image(plan, pe, image_bytes, disasm)
    except GateError as err:
        r = err.record
        if r.get("location_kind") == "byte":
            try:
                r["file_offset"] = pe.offset(r["rva"], 1)
            except GateError:
                r["file_offset"] = None  # Includes virtual zero-fill and an EOF coordinate.
        raise


def compare_image(plan, pe, image_bytes, disasm):
    report = read_json(checked_file(plan["build"]))
    if report["format"] == "m1-integrated-build-1":
        from production import compare_production
        return compare_production(plan, report, pe, image_bytes, disasm)
    require(report["format"] == "m1-fixture-build-2", "preservation record format")
    image_count = 0
    for item in report["outputs"].values():
        if difference_path(item, plan["image"]) is None:
            image_count += 1
            if image_count > 1:
                agree(image_count, 1, "plan and build bind one identical final file")
    agree(image_count, 1, "plan and build bind one identical final file")
    tools = (item for name, item in report["tools"].items() if name != ARCHIVE)
    for t in (report["tool"], *tools, *report["inputs"].values()):
        checked_file(t)
    modules = plan["objects"]
    records = report["outputs"]
    cwd = Path(report["cwd"])
    map_bytes = checked_file(records[plan["map"]])
    chains, last = validate_build(plan, report)
    archive = Path(report["tools"][ARCHIVE]["path"]).resolve()
    map_checks = FixtureMapChecks(pe, modules, cwd, last["inputs"])
    parts, symbols, loads, fills = link_map(map_bytes, pe.base, map_checks.admit)
    # GNU ld names its export and base-relocation table generator in the map.
    agree(loads.count("dll stuff"), 1, "unique GNU synthetic directory producer")
    synthetic = [p for p in parts if p["owner"] == "dll stuff"]
    agree(sorted((p["section"], p["rva"], p["size"]) for p in synthetic),
          sorted((name, *pe.dirs[index]) for name, index in ((".edata", 0), (".reloc", 5)) if pe.dirs[index][1]),
          "GNU synthetic contributions bind exact PE directories")
    loads = [n for n in loads if n != "dll stuff"]
    agree([str((cwd / n).resolve()) for n in loads], [v["path"] for v in last["inputs"]],
          "positive linker input inventory")
    agree([str((cwd/n).resolve()) for n in last["stdout"].splitlines()], [str((cwd/n).resolve()) for n in loads], "link trace vs map")
    rows = dump_rows(disasm, pe.base)
    def inspect_slot(slot):
        require(isinstance(slot["symbol"], str), "unsupported ordinal import",
                module=slot["module"], symbol=slot["symbol"], rva=slot["rva"])
        name = slot["symbol"]
        require(isinstance(name, str) and "__imp_"+name in symbols, "map import binding absent", symbol=name)
        agree(symbols["__imp_"+name], slot["rva"], "object import binding matches actual PE slot", symbol=name)
    imports = pe.matched_imports(plan["imports"], "expected import set", inspect_slot)
    slots = {slot["rva"]:slot for slot in imports}
    rels = pe.relocations()
    groups = []
    padding = []
    fixups = []
    preserved = []
    owned_names = set()
    ex = pe.exports()
    for obj, m in modules.items():
        require(m["role"] in {"owned", "trusted startup"}, "unrecognized object role")
        att_name = m["assembly"]
        co = COFF(checked_file(records[obj]))
        asm_bytes = checked_file(records[att_name])
        source = report["inputs"][m["source"]]
        actual = chains[obj]
        objrows = [p for p in parts if p["owner"] == obj]
        objparts = {p["section"]: p for p in objrows}
        agree(len(objrows), len(objparts), "duplicate object contribution", object=obj)
        agree(sorted(objparts), sorted(k for k, v in co.sections.items() if v["bytes"]), "object section coverage", object=obj)
        preserved.append({"object": records[obj], "assembly": records[att_name], "source": source, "chain": actual, "parts": objparts})
        agree(sorted(co.symbols), sorted(m["symbols"]), "public COFF symbol inventory", object=obj)
        for name, (idx, off) in co.symbols.items():
            require(name in symbols and name in ex and co.names[idx] in objparts, "missing linked symbol", symbol=name)
            expect_rva = objparts[co.names[idx]]["rva"]+off
            agree(symbols[name], expect_rva, "map/COFF symbol address", symbol=name)
            agree(ex[name], expect_rva, "PE export address", symbol=name)
        expected_sections = {}
        for section, part in objparts.items():
            expected_bytes, relocations = relocation_bytes(pe, co, part, objparts, symbols, rels)
            expected_sections[section] = (part["rva"], expected_bytes)
            fixups.extend(relocations)
        if m["role"] == "owned":
            owned_names.update(m["symbols"])
            checked = {}
            def start_group(name, group):
                kind = m["symbols"][name]
                require(kind in {"code", "data"}, "unknown owned range kind", symbol=name)
                checked[name] = GroupComparison(pe, rows, symbols, name, kind, group, expected_sections[group["section"]])
                return checked[name]
            assembly(asm_bytes, m["symbols"], start_group)
            local = [checked[name].result() for name in m["symbols"]]
            groups += local
            padding += coverage(pe, rows, local, objparts)
        for section, (rva, expected_bytes) in expected_sections.items():
            owner_section = pe.section(rva, len(expected_bytes))
            index = rva - owner_section["rva"]
            mapped = pe.mapped_section(owner_section)
            mismatch_bytes(mapped[index:index+len(expected_bytes)], expected_bytes, section, rva, obj)
    require(any(g["kind"] == "code" for g in groups), "zero owned function selection")
    require(sum(m["role"] == "trusted startup" for m in modules.values()) == 1, "unique trusted pre-entry startup")
    agree(sorted(rels), sorted(f["rva"] for f in fixups if f["kind"] == 1), "base relocation coverage")
    agree(pe.entry, symbols[plan["entry"]], "PE startup entry")
    require(any(m["role"] == "trusted startup" and plan["entry"] in m["symbols"] for m in modules.values()), "trusted ready gate owner")
    members, original_thunks = imported_members(report["tools"]["kernel32 import archive"], parts)
    classes = classification(pe, rows, parts, fills, modules, archive, slots, original_thunks, symbols)
    callable_rvas = {symbols[n] for m in modules.values() for n, t in m["symbols"].items() if t == "code"}
    data_rvas = {symbols[n] for m in modules.values() for n, t in m["symbols"].items() if t == "data"}
    for g in groups:
        for item in g["items"]:
            op = item.get("operation", ())
            for arg in op[2:]:
                if arg[0] == "target":
                    require(arg[1] in callable_rvas, "unknown call destination", rva=item["rva"])
                if arg[0] == "rip":
                    require(arg[1] in data_rvas, "unclassified symbolic data", rva=item["rva"])
    data_ranges = data_inventory(pe, parts, map_bytes, modules, map_checks.words)
    return {"status": "MATCH", "scope": plan["profile"], "archive_members": members, "noncode_regions": data_ranges, "file_layout": file_layout(pe), "image_sha256": digest(image_bytes),
            "map": records[plan["map"]], "archives": [report["tools"]["kernel32 import archive"]],
            "tools": [report["tool"], *report["tools"].values(), *plan["decoder_tools"]],
            "instructions_and_data": groups, "object_alignment": padding, "code_regions": classes,
            "coff_fixups": fixups, "base_relocations": rels, "imports": list(slots.values()),
            "synthetic_linker_directories": synthetic, "entry_rva": pe.entry, "sections": pe.sections, "preserved": preserved, "dump_sha256": digest(disasm)}


def decode(plan, work):
    image = Path(plan["image"]["path"])
    raw = checked_file(plan["image"])
    if plan.get("profile") == "m1-integrated-regular":
        from production_profile import decide
        decide(plan, PE(raw))
    require(work.is_absolute() and not work.exists(), "fresh decoder directory")
    work.mkdir(parents=True)
    decoder = plan["decoder_tools"][0]["path"]
    for t in plan["decoder_tools"]:
        checked_file(t)
    output = work/"disassembly.txt"
    args = [decoder, "/nologo", "/disasm:bytes", "/out:"+str(output), str(image)]
    result = subprocess.run(args, cwd=work, env=plan["decoder_environment"], capture_output=True, timeout=30)
    require(result.returncode == 0, "Microsoft decoder failed", exit=result.returncode, stderr=result.stderr[:2048].hex())
    dump = blob(output, MAX_TEXT)
    record = compare(plan, raw, dump)
    checked_file(plan["image"])
    record["decoder_invocation"] = {"argv": args, "cwd": str(work), "environment": plan["decoder_environment"],
                                  "stdout": result.stdout.hex(), "stderr": result.stderr.hex(), "exit": result.returncode}
    return record


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan", type=Path)
    p.add_argument("plan_sha256")
    p.add_argument("new_workdir", type=Path)
    p.add_argument("receipt", type=Path)
    a = p.parse_args()
    try:
        receipt = decode(read_plan(a.plan, a.plan_sha256), a.new_workdir.resolve())
        receipt["plan_sha256"] = a.plan_sha256
    except GateError as err:
        receipt = err.record
        if "directory_decision" in receipt:
            receipt["plan_sha256"] = a.plan_sha256
    except (OSError, TypeError, ValueError, KeyError, IndexError, OverflowError, subprocess.SubprocessError) as err:
        receipt = {"status": "INCOMPLETE", "check": str(err)}
    write_record(a.receipt, receipt)
    print(receipt["status"], receipt.get("check", ""))
    raise SystemExit(0 if receipt["status"] == "MATCH" else 1)
