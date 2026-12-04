"""Verified AMD64 startup storage in the five M1 production images."""
from pathlib import Path
from image import require

CALLBACK_OBJECT = 'lib64_libmsvcrt_extra_a-invalid_parameter_handler.o'
STARTUP_OBJECTS = {
    'crt2.o': {
        'input': 'crt2.o',
        'input_sha256': '6904489841a7d0d71aed3f49bfca3f722ae9e7c5073c1716f48b2c6be4502e83',
        'object_sha256': '6904489841a7d0d71aed3f49bfca3f722ae9e7c5073c1716f48b2c6be4502e83',
        "symbols": {
            'has_cctor': (0, 4),
            'managedapp': (4, 4),
            'envp': (8, 8),
            'argv': (16, 8),
            'argc': (24, 4),
        },
    },
    'lib64_libmingw32_a-gccmain.o': {
        'input': 'libmingw32.a',
        'input_sha256': 'dd2c318b763fd2fabcd75a586ca885969b51a3c380f443f0621594dfe514f149',
        'object_sha256': '02f7f54d2ff6dd691f004ba21131deec618a1ebdc942560bdc960974a3759087',
        "symbols": {
            'initialized.0': (0, 4),
        },
    },
    'lib64_libmingw32_a-natstart.o': {
        'input': 'libmingw32.a',
        'input_sha256': 'dd2c318b763fd2fabcd75a586ca885969b51a3c380f443f0621594dfe514f149',
        'object_sha256': 'e3ce1a946a0caa9f03de18a1ae995b90dd4929c2a62e852d6c9298f33e15ace9',
        "symbols": {
            '__native_startup_lock': (0, 8),
            '__native_startup_state': (8, 4),
        },
    },
    'lib64_libmingw32_a-pseudo-reloc.o': {
        'input': 'libmingw32.a',
        'input_sha256': 'dd2c318b763fd2fabcd75a586ca885969b51a3c380f443f0621594dfe514f149',
        'object_sha256': 'e3b0d1539b94078245fc2e81edb189abb60c73778f21e07fe2c5490c0b357f96',
        "symbols": {
            'was_init.0': (0, 4),
            'maxSections': (4, 4),
            'the_secs': (8, 8),
        },
    },
    'lib64_libmsvcrt_extra_a-invalid_parameter_handler.o': {
        'input': 'libmsvcrt.a',
        'input_sha256': '277843f78458aaaeb5f844e665d8fde609a816c6452685c42ab1d4359b4bedd0',
        'object_sha256': 'd8ad00bf947767b3461fb45bc88e51783044ff17a4a0a7fa96d85fbc5d351c53',
        "symbols": {
            'handler': (0, 8),
        },
    },
}


# Additional writable declarations from these same objects. Pointer cells outside
# the explicitly observed startup assignments retain their loader-adjusted value.
ADDITIONAL = {
    ("lib64_libmingw32_a-gccmain.o", ".data"): [("p.1", 0, 8, True)],
    ("lib64_libmingw32_a-natstart.o", ".data"): [
        ("__native_vcclrit_reason", 0, 4, False), ("__native_dllmain_reason", 4, 4, False)],
    (CALLBACK_OBJECT, ".data"): [
        ("__imp__get_invalid_parameter_handler", 0, 8, True),
        ("__imp__set_invalid_parameter_handler", 8, 8, True)],
    ("crt2.o", "COMMON"): [
        ("__dyn_tls_init_callback", 0, 8, True),
        ("__mingw_register_thread_local_exe_atexit_callback_ptr", 8, 8, True)],
}


def startup_ranges(static, pe):
    """Use only exact object contributions in the approved static receipt."""
    records = []
    crt_entries = [r for r in static["ranges"] if r.get("section") == ".text" and
                   r.get("input_section") == ".text" and r.get("class") == "compared" and
                   static["objects"].get(r.get("owner"), {}).get("sha256") == STARTUP_OBJECTS["crt2.o"]["object_sha256"]]
    require(len(crt_entries) == 1, "unique startup callback code contribution")
    seen = set()
    for part in static["ranges"]:
        area = part.get("input_section")
        output = ".bss" if area == "COMMON" else area
        basis = "zero-initialized COMMON allocation" if area == "COMMON" else "relocated original COFF contribution"
        if (area not in (".bss", ".data", "COMMON") or part.get("section") != output
                or part.get("class") != "compared" or part.get("basis") != basis):
            continue
        owner = part["owner"]
        item = static["objects"][owner]
        parent = item.get("archive", item)
        name = item.get("member") or Path(parent["path"]).name
        spec = STARTUP_OBJECTS.get(name)
        if spec is None or (area != ".bss" and (name, area) not in ADDITIONAL):
            continue
        require(Path(parent["path"]).name == spec["input"] and parent["sha256"] == spec["input_sha256"]
                and item["sha256"] == spec["object_sha256"], "startup link-input identity", object=name)
        key = (name, area)
        require(key not in seen, "ambiguous startup contribution", object=name, input_section=area)
        seen.add(key)
        if area == ".bss":
            fields = [(sym, offset, size, False) for sym, (offset, size) in spec["symbols"].items()]
        else:
            fields = ADDITIONAL[key]
        for symbol, offset, size, retain in fields:
            start = part["rva"] + offset
            section = pe.section(start, size)
            require(offset + size <= part["size"] and section["name"] == output and
                    section["flags"] & 0x80000000 and not section["flags"] & 0x20000000,
                    "startup symbol outside writable non-code contribution", object=name, symbol=symbol)
            records.append(dict(object=name, symbol=symbol, rva=start, bytes=size, section=output,
                                compare_exact=retain,
                                link_input=spec["input"], input_sha256=spec["input_sha256"], object_sha256=spec["object_sha256"]))
            if name == CALLBACK_OBJECT and symbol == "handler":
                records[-1]["code_target_rva"] = crt_entries[0]["rva"]
    require(seen == {(name, ".bss") for name in STARTUP_OBJECTS} | set(ADDITIONAL), "incomplete startup contribution inventory")
    records.sort(key=lambda row: row["rva"])
    require(all(a["rva"] + a["bytes"] <= b["rva"] for a, b in zip(records, records[1:])),
            "overlapping startup symbols")
    return records


def compare_ready_section(section, disk, expected, live, records, loader_writes, evidence, base):
    """Compare all protected bytes and retain both byte strings for each named symbol."""
    from assembly import mismatch_bytes
    start = section["rva"]
    cursor = 0
    for record in records:
        offset = record["rva"] - start
        if not 0 <= offset < len(live):
            continue
        end = offset + record["bytes"]
        require(section["name"] == record["section"] and section["flags"] & 0x80000000
                and not section["flags"] & 0x20000000 and cursor <= offset < end <= len(live),
                "invalid ready storage interval", symbol=record["symbol"])
        overlaps_write = any(at < start + end and start + offset < at + len(value)
                             for at, value in loader_writes.items())
        mismatch_bytes(live[cursor:offset], expected[cursor:offset], section["name"], start + cursor,
                       "mapped section after exact loader writes", range_start=start)
        evidence.append({**record, "disk_hex":disk[offset:end].hex(), "ready_hex":live[offset:end].hex(),
                         "changed": disk[offset:end] != live[offset:end]})
        if record["compare_exact"] or overlaps_write:
            mismatch_bytes(live[offset:end], expected[offset:end], section["name"], start + offset,
                           "mapped section after exact loader writes", range_start=start)
        if "code_target_rva" in record:
            require(int.from_bytes(live[offset:end], "little") == base + record["code_target_rva"],
                    "startup callback binding", symbol=record["symbol"])
        cursor = end
    mismatch_bytes(live[cursor:], expected[cursor:], section["name"], start + cursor,
                   "mapped section after exact loader writes", range_start=start)
