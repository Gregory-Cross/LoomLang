"""Read only the fixed PE ranges of the child created by launcher.py."""
import ctypes as C
from ctypes import wintypes as W
import os
from pathlib import Path
import struct

from image import frontier, PE, GateError, agree, checked_file, digest, natural, require
from assembly import mismatch_bytes
from linkdata import virtual_extents
from production_profile import PROFILE, resolved_import

K = C.WinDLL("kernel32", use_last_error=True)
PTR = C.c_void_p
SIZE = C.c_size_t


class ModuleInfo(C.Structure):
    _fields_ = [("base", PTR), ("size", W.DWORD), ("entry", PTR)]


def api(name, returns, *args):
    f = getattr(K, name)
    f.argtypes = list(args)
    f.restype = returns
    return f


def win(value, name):
    if not value:
        raise GateError("INCOMPLETE", name, winerror=C.get_last_error())
    return value


enum_mod = api("K32EnumProcessModulesEx", W.BOOL, W.HANDLE, C.POINTER(PTR), W.DWORD, C.POINTER(W.DWORD), W.DWORD)
mod_info = api("K32GetModuleInformation", W.BOOL, W.HANDLE, PTR, C.POINTER(ModuleInfo), W.DWORD)
mod_path = api("K32GetModuleFileNameExW", W.DWORD, W.HANDLE, PTR, W.LPWSTR, W.DWORD)
map_path = api("K32GetMappedFileNameW", W.DWORD, W.HANDLE, PTR, W.LPWSTR, W.DWORD)
proc_path = api("QueryFullProcessImageNameW", W.BOOL, W.HANDLE, W.DWORD, W.LPWSTR, C.POINTER(W.DWORD))
dos_device = api("QueryDosDeviceW", W.DWORD, W.LPCWSTR, W.LPWSTR, W.DWORD)
read_memory = api("ReadProcessMemory", W.BOOL, W.HANDLE, PTR, PTR, SIZE, C.POINTER(SIZE))
proc_times = api("GetProcessTimes", W.BOOL, W.HANDLE, C.POINTER(W.FILETIME), C.POINTER(W.FILETIME),
               C.POINTER(W.FILETIME), C.POINTER(W.FILETIME))
proc_id = api("GetProcessId", W.DWORD, W.HANDLE)


def norm(path):
    return os.path.normcase(os.path.normpath(str(path)))


def file_id(path):
    st = os.stat(path)
    require(st.st_ino != 0, "file identity unavailable", path=str(path))
    return {"device": st.st_dev, "file_index": st.st_ino, "bytes": st.st_size}


def device_name(path):
    drive, rest = os.path.splitdrive(str(path))
    buf = C.create_unicode_buffer(32768)
    win(dos_device(drive, buf, len(buf)), "QueryDosDeviceW")
    return buf.value+rest


def process_identity(child):
    h = int(child._handle)
    times = [W.FILETIME() for i in range(4)]
    win(proc_times(h, *(C.byref(t) for t in times)), "GetProcessTimes")
    pid = win(proc_id(h), "GetProcessId")
    agree(pid, child.pid, "created child PID")
    return {"pid": pid, "creation_filetime": (times[0].dwHighDateTime<<32)|times[0].dwLowDateTime}


def module_handles(required_bytes, width, handles, capacity):
    require(natural(required_bytes) and natural(width) and width > 0, "module count extent")
    count, remainder = divmod(required_bytes, width)
    def candidates():
        for i in range(count):
            require(i < len(handles) and handles[i], "unreadable module handle", index=i)
            yield handles[i]
        require(count > 0 and not remainder, "module-count alignment")
    return frontier(candidates(), capacity, "loaded module count")


def module_inventory(child, plan, main_bytes):
    h = int(child._handle)
    size = W.DWORD(32768)
    buf = C.create_unicode_buffer(size.value)
    win(proc_path(h, 0, buf, C.byref(size)), "QueryFullProcessImageNameW")
    main_path = plan["image"]["path"]
    agree(norm(buf.value), norm(main_path), "created image path")
    handles = (PTR*257)()  # Includes the first unbudgeted handle.
    size = W.DWORD()
    win(enum_mod(h, handles, C.sizeof(handles), C.byref(size), 3), "EnumProcessModulesEx")
    addresses = module_handles(size.value, C.sizeof(PTR), handles, 256)
    inputs = {k.lower(): v for k, v in plan["system_modules"].items()}
    main_name = Path(main_path).name.lower()
    require(main_name not in inputs, "unique main module name")
    allowed = {main_name: plan["image"], **inputs}
    modules = {}
    for address in addresses:
        win(address, "null module handle")
        n = win(mod_path(h, address, buf, len(buf)), "GetModuleFileNameExW")
        require(n < len(buf)-1, "module path truncation")
        path = buf.value
        name = Path(path).name.lower()
        require(name in allowed and name not in modules, "unexpected or ambiguous loaded module", module=name, path=path)
        item = allowed[name]
        agree(norm(path), norm(item["path"]), "module path", module=name)
        mapped = C.create_unicode_buffer(len(buf))
        n = win(map_path(h, address, mapped, len(mapped)), "GetMappedFileNameW")
        require(n < len(mapped)-1, "mapped device path truncation")
        agree(norm(mapped.value), norm(device_name(item["path"])), "mapped device file path", module=name)
        observed_id = file_id(path)
        agree(observed_id, file_id(item["path"]), "module file identity", module=name)
        pe = PE(main_bytes if name == main_name else checked_file(item))
        mi = ModuleInfo()
        win(mod_info(h, address, C.byref(mi), C.sizeof(mi)), "GetModuleInformation")
        agree(mi.base, address, "mapped module base", module=name)
        agree(mi.size, pe.size, "mapped SizeOfImage", module=name)
        agree(mi.entry or 0, (address+pe.entry if pe.entry else 0), "mapped entry address", module=name)
        rec = {"name": name, "path": path, "mapped_device_path": mapped.value, "file_identity": observed_id,
             "sha256": item["sha256"], "base": address, "entry": mi.entry, "size": mi.size}
        modules[name] = (pe, rec)
    optional = set(plan.get("optional_system_modules", []))
    require(optional <= set(inputs) and optional.isdisjoint({row[0] for row in plan["imports"]}),
            "invalid optional loader dependency")
    agree(sorted(set(modules)-optional), sorted(set(allowed)-optional), "exact required loaded dependency set")
    return main_name, modules


def expected_loader_writes(pe, modules, plan, base):
    delta = base-pe.base
    updates = {}
    fixups = []
    iat = []
    def store(at, value):
        for neighbor in range(at-7, at+8):
            if neighbor in updates:
                require(False, "overlapping loader writes", rva=max(at, neighbor))
        updates[at] = value

    for rva in pe.iter_relocations():
        original, = pe.values(rva, "<Q")
        require(pe.base <= original < pe.base+pe.size, "unclassified absolute relocation target", rva=rva)
        val = original+delta
        store(rva, struct.pack("<Q", val))
        fixups.append({"rva": rva, "width": 8, "disk": original, "delta": delta, "expected": val})
    def check_slot(slot):
        require(isinstance(slot["symbol"], str), "unsupported ordinal import", module=slot["module"],
                symbol=slot["symbol"], rva=slot["rva"])
        target, chain = resolved_import(modules, slot["module"], slot["symbol"],
                                       production=plan.get("profile") == PROFILE)
        at = slot["rva"]
        agree([slot["module"], slot["symbol"]] in plan["imports"], True, "permitted import", rva=at)
        require(at not in updates, "IAT overlaps base relocation", rva=at)
        store(at, struct.pack("<Q", target))
        iat.append({**slot, "expected_address": target, "resolution": chain})
    pe.matched_imports(plan["imports"], "loaded import inventory", check_slot)
    fixups.sort(key=lambda row: row["rva"])
    return updates, fixups, iat


def attest(child, plan, raw, production_decision=None, static=None, storage_evidence=None):
    main, modules = module_inventory(child, plan, raw)
    pe, rec = modules[main]
    base = rec["base"]
    if production_decision is None:
        for directory in sorted(set(range(16))-{0, 1, 5, 12}):
            require(pe.dirs[directory] == (0, 0), "unsupported main-image loader directory", index=directory)
    else:
        from production_profile import decide
        agree(decide(plan, pe), production_decision, "same-child production directory decision")
    # Only the main image's validated header or individual virtual section is readable here.
    extents = virtual_extents(pe)
    permitted = {(0, pe.headers)}|{(s["rva"], s["size"]) for s in pe.sections}
    for entry in extents:
        if entry["padding"]:
            permitted.add((entry["rva"]+entry["content"], entry["padding"]))
    def read_section(rva, n):
        require((rva, n) in permitted and 0 <= rva < rva+n <= pe.size,
                "outside verified main-image range", rva=rva, size=n)
        amount = SIZE()
        buf = C.create_string_buffer(n)
        win(read_memory(int(child._handle), base+rva, buf, n, C.byref(amount)), "ReadProcessMemory main-image range "+hex(rva))
        agree(amount.value, n, "short mapped range", rva=rva)
        return buf.raw
    hdr = read_section(0, pe.headers)
    expected_header = bytearray(raw[:pe.headers])
    # Windows can materialize the assigned VA in OptionalHeader.ImageBase.
    base_field = pe.image_base_offset
    require(base_field+8 <= len(hdr), "ImageBase field outside mapped header")
    observed_header_base = int.from_bytes(hdr[base_field:base_field+8], "little")
    require(observed_header_base in {pe.base, base}, "unknown mapped OptionalHeader.ImageBase",
            preferred=pe.base, assigned=base, actual=observed_header_base)
    expected_header[base_field:base_field+8] = observed_header_base.to_bytes(8, "little")
    mismatch_bytes(hdr, expected_header, "headers", 0, "mapped headers")
    updates, fixups, iat = expected_loader_writes(pe, modules, plan, base)
    evidence = [{"section": "headers", "rva": 0, "bytes": len(hdr), "sha256": digest(hdr),
               "expected_sha256": digest(expected_header), "disk_sha256": digest(raw[:pe.headers]),
               "image_base_field": {"offset": base_field, "width": 8, "preferred": pe.base, "assigned": base,
                                   "observed": observed_header_base}}]
    from startup_storage import compare_ready_section, startup_ranges
    storage = startup_ranges(static, pe) if production_decision is not None else []
    applied = set()
    for sec in pe.sections:
        start = sec["rva"]
        disk = pe.mapped_section(sec)
        expected = bytearray(disk)
        for at, value in updates.items():
            if start <= at < start+len(expected):
                offset = at-start
                require(offset+len(value) <= len(expected), "split loader slot", rva=at)
                expected[offset:offset+len(value)] = value
                applied.add(at)
        live = read_section(start, len(expected))
        compare_ready_section(sec, disk, expected, live, storage, updates, storage_evidence, base)
        for cell in iat:
            if start <= cell["rva"] < start+len(expected):
                cell["observed_address"] = struct.unpack_from("<Q", live, cell["rva"]-start)[0]
                agree(cell["observed_address"], cell["expected_address"], "actual loaded IAT target",
                      rva=cell["rva"], module=cell["module"], symbol=cell["symbol"])
        for fix in fixups:
            if start <= fix["rva"] < start+len(expected):
                fix["observed"] = struct.unpack_from("<Q", live, fix["rva"]-start)[0]
                agree(fix["observed"], fix["expected"], "actual relocated pointer", rva=fix["rva"])
        evidence.append({"section": sec["name"], "rva": start, "bytes": len(live), "flags": sec["flags"],
                         "zero_fill": max(0, sec["size"]-sec["raw_size"]), "disk_mapped_sha256": digest(disk),
                         "expected_sha256": digest(expected), "observed_sha256": digest(live)})
    for entry in extents:
        n = entry["padding"]
        if n:
            rva = entry["rva"]+entry["content"]
            live = read_section(rva, n)
            mismatch_bytes(live, bytes(n), entry["section"], rva, "mapped alignment after named range")
            evidence.append({"section": entry["section"], "class": "mapped zero alignment", "rva": rva,
                             "bytes": n, "expected_sha256": digest(bytes(n)), "observed_sha256": digest(live)})
    agree(sum(e["bytes"] for e in evidence), pe.size, "full main image allocation coverage")
    agree(sorted(applied), sorted(updates), "coverage of loader writes")
    # Repeat the finite module snapshot immediately before returning the held child.
    last_main, last_modules = module_inventory(child, plan, raw)
    agree(last_main, main, "stable main module")
    agree({k: v[1] for k, v in last_modules.items()}, {k: v[1] for k, v in modules.items()}, "stable loaded module identities")
    return {"module_snapshot_rechecked": True, "process": process_identity(child), "main": main, "main_file": rec, "load_delta":base-pe.base,
            "modules": [r for _, r in modules.values()], "relocations": fixups, "iat": iat, "ranges": evidence}
