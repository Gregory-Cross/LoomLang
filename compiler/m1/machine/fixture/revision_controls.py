"""Location, limit and post-release fault controls for the piece-5 launcher and comparer."""
import argparse
import struct
import sys
import threading
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from assembly import assembly, compare_group
from image import PE, GateError, agree, check_coordinate, blob, checked_file, digest, read_json, require
from linkdata import imported_members
from machine import classification, compare, link_map, read_plan, write_record
import launcher
from image import terminator
from mapped import resolved_import


def catch_at(operation, expected):
    try:
        operation()
    except GateError as err:
        for key, value in expected.items():
            require(key in err.record, "missing control refusal field", field=key)
            compare_field = agree if key == "seconds" else check_coordinate
            compare_field(err.record[key], value, "control refusal field", field=key)
        return err.record
    raise GateError("MISMATCH", "control accepted", expected=expected)


def compound(plan):
    # Each of the two directives belongs to the same supplemental passive data range.
    text = b".globl pair\n.section .rdata,\"dr\"\npair:\n.long 5\n.long 0\n"
    group = assembly(text, {"pair": "data"})["pair"]
    raw = checked_file(plan["image"])
    pe = PE(raw)
    start = pe.exports()["m1_word"]
    symbols = {"pair": start}
    compare_group(pe, {}, symbols, "pair", "data", group)
    mutant = bytearray(raw)
    mutant[pe.offset(start+6, 1)] = 3
    changed = PE(bytes(mutant))
    before, after = pe.read(start, 8), changed.read(start, 8)
    diffs = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
    agree(len(diffs), 1, "one independent compound difference")
    i = diffs[0]
    observed = catch_at(lambda: compare_group(changed, {}, symbols, "pair", "data", group),
                        {"status": "MISMATCH", "check": "range byte", "origin": "pair", "section": ".rdata",
                         "range_start_rva": start, "offset": i, "rva": start+i,
                         "expected": before[i], "actual": after[i]})
    return {"observed": observed, "independent_offset": i, "saved_assembly": text.decode(),
            "positive": before.hex(), "passive": after.hex()}


def import_ordinal(plan, dump):
    raw = checked_file(plan["image"])
    pe = PE(raw)
    lookup, _, _, _, iat = pe.values(pe.dirs[1][0], "<IIIII")
    mutant = bytearray(raw)
    struct.pack_into("<Q", mutant, pe.offset(lookup+8, 8), (1 << 63) | 7)
    rows = PE(bytes(mutant)).imports()
    require(isinstance(rows[0]["symbol"], str), "name import precondition")
    check_coordinate(rows[1]["symbol"], 7, "ordinal import precondition")
    return catch_at(lambda: compare(plan, bytes(mutant), dump),
                    {"status": "INCOMPLETE", "check": "unsupported ordinal import", "module": rows[0]["module"],
                     "symbol": 7, "rva": iat+8})


def member_selection(plan, baseline, dump):
    # Exchange the final ReadFile and WriteFile slots only in an inert in-memory comparison.
    # Both are allowed imports. The original WriteFile archive relocation still names WriteFile.
    image = checked_file(plan["image"])
    pe = PE(image)
    archive = baseline["archives"][0]
    parts, symbols, _, fills = link_map(checked_file(baseline["map"]), pe.base)
    _, members = imported_members(archive, parts)
    slots = {x["rva"]: x for x in pe.imports()}
    region = next(x for x in baseline["code_regions"] if x.get("symbol") == "WriteFile")
    rva = region["rva"]
    other = next(at for at, x in slots.items() if x["symbol"] == "ReadFile")
    copy = bytearray(image)
    struct.pack_into("<i", copy, pe.offset(rva+2, 4), other-(rva+6))
    changed = PE(bytes(copy))
    good, bad = pe.read(rva, 8), changed.read(rva, 8)
    first = next(i for i in range(8) if good[i] != bad[i])
    from assembly import dump_rows
    # The separate decoder listing is needed for the executable linker's padding only.
    rows = dump_rows(dump, pe.base)
    observed = catch_at(lambda: classification(changed, rows, parts, fills, plan["objects"],
                                               Path(archive["path"]).resolve(), slots, members, symbols),
                        {"status": "MISMATCH", "check": "range byte", "origin": region["archive_member"],
                         "rva": rva+first, "section": ".text", "range_start_rva": rva, "offset": first,
                         "expected_byte": good[first], "actual_byte": bad[first]})
    return {"observed": observed, "genuine_original_relocation": region["original_relocation"],
            "expected_slot": region["iat"], "other_permitted_slot": other}


def descriptor_bound():
    # One empty per-module thunk list permits a finite fixture at the exact descriptor ceiling.
    class Descriptors:
        def __init__(self, size, terminal=None, backed=None):
            backed = size if backed is None else backed
            self.data = bytes(backed)
            self.headers = 0
            self.sections = [{"rva": 4096, "size": max(size, backed), "raw": 0, "raw_size": backed}]
            self.terminal = terminal
            self.dirs = [(0, 0), (4096, size)]

        read = PE.read
        offset = PE.offset
        section = PE.section

        def values(self, rva, fmt):
            if fmt != "<IIIII":
                return (0,)
            self.read(rva, 20)
            return (0, 0, 0, 0, 0) if rva == self.terminal else (100, 0, 0, 200, 300)

        def name(self, rva):
            return "kernel32.dll"

    results = []
    for count, tail, status in ((2047, 1, "INCOMPLETE"), (2048, 0, "INCOMPLETE"),
                                (2048, 1, "INCOMPLETE"), (2048, 19, "INCOMPLETE"), (2049, 0, "CAPPED")):
        size = 20*count + tail
        index = min(count, 2048)
        check = "import descriptor scan" if status == "CAPPED" else "import directory missing terminator"
        failure = catch_at(lambda: PE.imports(Descriptors(size)),
                           {"status": status, "check": check, "index": index,
                            "rva": 4096+20*index, "offset": 20*index})
        results.append({"bytes": size, "observed": failure})
    agree(PE.imports(Descriptors(40961, 4096 + 20*2047)), [], "last complete descriptor terminates")
    for backed in (40979, 40980, 40981):
        full = backed >= 40980
        failure = catch_at(lambda: PE.imports(Descriptors(40980, backed=backed)),
                           {"status": "CAPPED" if full else "INCOMPLETE",
                            "check": "import descriptor scan" if full else "RVA lacks file bytes",
                            "rva": 4096+40960, "index": 2048, "offset": 40960})
        results.append({"bytes": 40980, "backed": backed, "observed": failure})
    return results


def boundary_controls():
    observations = []
    for marker, limit in ((b"\0", 1025), (b"/\n", 1024)):
        label = "control name"
        end = b"a" * (limit - len(marker)) + marker
        agree(terminator(end, 0, limit, marker, limit, label), limit-len(marker), "last legal terminator")
        for extra, status in ((0, "INCOMPLETE"), (1, "CAPPED")):
            data = b"a" * (limit + extra)
            check = "unterminated " + label if not extra else label + " terminator scan"
            observations.append(catch_at(lambda: terminator(data, 0, len(data), marker, limit, label),
                                         {"status": status, "check": check, "offset": 0}))

    class Thunks:
        dirs = [(0, 0), (128, 20)]

        def __init__(self, tail):
            self.tail = tail

        def values(self, rva, fmt):
            if fmt == "<IIIII":
                return (1024, 0, 0, 512, 1024)
            self.read(rva, 8)
            return (1 << 63,)

        def name(self, rva):
            return "control.dll"

        def read(self, rva, n):
            require(rva + n <= 1024 + 8192*8 + self.tail, "word outside test extent", rva=rva, size=n)
            return bytes(n)

    for tail in (0, 7, 8, 9):
        status, check = ("CAPPED", "import thunks") if tail >= 8 else ("INCOMPLETE", "word outside test extent")
        observations.append(catch_at(lambda: PE.imports(Thunks(tail)),
                                     {"status": status, "check": check, "rva": 1024+8192*8}))

    class Exports:
        def exports(self):
            return symbols

        def section(self, rva):
            return {"flags": 0x20000000}

    symbols = {str(i): "control."+str(i+1) for i in range(16)}
    modules = {"control.dll": (Exports(), {"base": 4096})}
    for target, status, check in (("control.0", "INCOMPLETE", "cyclic forwarded import"),
                                  ("control.missing", "INCOMPLETE", "missing pinned export"),
                                  ("control.16", "CAPPED", "export forwarding depth")):
        symbols["15"] = target
        symbols["16"] = 1
        observations.append(catch_at(lambda: resolved_import(modules, "control.dll", "0"),
                                     {"status": status, "check": check, "module": "control.dll",
                                      "symbol": target.split(".")[1]}))
    symbols["15"] = 1
    address, chain = resolved_import(modules, "control.dll", "0")
    agree([address, len(chain)], [4097, 16], "terminal export at limit")
    return observations


def sequence_failure():
    observations = {"events": ["captured"], "input_released": True}
    launcher.record_failure(observations, OSError("first error only"), "close stdout")
    capped = GateError("CAPPED", "worker join deadline", worker="stderr", seconds=1)
    launcher.record_failure(observations, capped, "cleanup")
    first_pair = launcher.final_receipt(observations)
    agree({k: v for k, v in first_pair.items() if k not in ("events", "input_released", "failures")},
          {"status": "CAPPED", "check": "worker join deadline", "worker": "stderr", "seconds": 1, "phase": "cleanup"},
          "second failure has only its own fields")
    agree([f["check"] for f in first_pair["failures"]], ["OSError", "worker join deadline"], "two failures in order")
    # Equal priority keeps the first, and a later lower priority stays in the history.
    launcher.record_failure(observations, GateError("CAPPED", "other cap", limit=3), "later")
    launcher.record_failure(observations, OSError("last error only"), "close stdin")
    receipt = launcher.final_receipt(observations)
    expected = [
        {"status": "INCOMPLETE", "check": "OSError", "detail": "first error only", "phase": "close stdout"},
        {"status": "CAPPED", "check": "worker join deadline", "worker": "stderr", "seconds": 1, "phase": "cleanup"},
        {"status": "CAPPED", "check": "other cap", "limit": 3, "phase": "later"},
        {"status": "INCOMPLETE", "check": "OSError", "detail": "last error only", "phase": "close stdin"},
    ]
    agree(first_pair["failures"], expected[:2], "earlier receipt preserves its original failure history")
    agree(receipt, {"events": ["captured"], "input_released": True, "failures": expected, **expected[1]},
          "fresh primary failure and chronological evidence")
    return receipt


def close_failure(plan, comparison, work):
    original = launcher.close_stream
    calls = []
    def close_once(stream):
        original(stream)
        calls.append(True)
        if len(calls) == 1:
            raise OSError("injected after closing the first output stream")
    with patch.object(launcher, "close_stream", close_once):
        result = launcher.run(plan, comparison, b"2", "fixture", work/"child")
    agree([result["status"], result["check"], result["phase"]], ["INCOMPLETE", "OSError", "close stdout"],
          "post-release failure site")
    agree(result["input_released"], True, "input release retained")
    agree(result["actual_child_stdin"], {"bytes": 1, "sha256": digest(b"2"), "EOF": True, "final": True},
          "transferred bytes survived cleanup")
    agree(result["process"], result["completed_process"], "creation identity retained")
    agree(result["loaded"]["process"], result["process"], "attestation retained")
    agree([result["stdout"]["hex"], result["stderr"]["bytes"], result["terminal_exit"]],
          ["370a", 0, 0], "captured output retained")
    agree(result["worker_stopped"], dict.fromkeys(["ready","stdin","stdout","stderr"], True), "workers terminated")
    agree(len(calls), 2, "cleanup continued after stdout failure")
    return result


def sender_start_failure(plan, comparison, work):
    original = threading.Thread.start
    def refuse_sender(thread):
        if thread.name == "m1-stdin":
            raise RuntimeError("injected sender start failure")
        return original(thread)
    with patch.object(threading.Thread, "start", refuse_sender):
        result = launcher.run(plan, comparison, b"2", "fixture", work/"child")
    agree([result["status"], result["check"], result["phase"], result["detail"]],
          ["INCOMPLETE", "RuntimeError", "capture", "injected sender start failure"], "pre-transfer failure site")
    agree([result["release_authorized"], result["input_released"]], [True, False], "authorization before transfer")
    agree(result["actual_child_stdin"], {"bytes": 0, "sha256": digest(b""), "EOF": False, "final": False},
          "no sender transfer")
    agree(result["process"], result["loaded"]["process"], "attested child identity")
    require("release-to-same-child" not in result["events"],
            "attested child retained without physical release")
    return result


def worker_limits():
    stop = threading.Event()
    thread = threading.Thread(target=stop.wait, daemon=True)
    thread.start()
    observations = []
    try:
        for phase, roles in (("capture", ("stdin", "stdout", "stderr")), ("cleanup", ("ready", "stdin", "stdout", "stderr"))):
            for name in roles:
                observations.append(catch_at(lambda: launcher.join_worker(thread, name, 0.001, phase),
                    {"status": "CAPPED", "check": "worker join deadline", "worker": name,
                     "phase": phase, "seconds": 0.001}))
    finally:
        stop.set()
        thread.join(2)
    require(not thread.is_alive(), "test worker stopped")
    return observations


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["compound","ordinal","member","descriptors","cleanup","sender-start","joins","boundaries","sequence"])
    parser.add_argument("plan", type=Path)
    parser.add_argument("plan_digest")
    parser.add_argument("comparison", type=Path)
    parser.add_argument("comparison_digest")
    parser.add_argument("dump", type=Path)
    parser.add_argument("new_workdir", type=Path)
    a = parser.parse_args()
    work = a.new_workdir.resolve()
    work.mkdir(parents=True, exist_ok=False)
    try:
        plan = read_plan(a.plan, a.plan_digest)
        data = blob(a.comparison, 8_000_000)
        agree(digest(data), a.comparison_digest, "comparison binding")
        rec = read_json(data)
        agree([rec["plan_sha256"], rec["status"]], [a.plan_digest, "MATCH"], "positive static comparison")
        dump = blob(a.dump, 8_000_000)
        agree(digest(dump), rec["dump_sha256"], "decoder binding")
        cases = {"compound": lambda: compound(plan), "ordinal": lambda: import_ordinal(plan, dump),
                 "member": lambda: member_selection(plan, rec, dump), "descriptors": descriptor_bound,
                 "cleanup": lambda: close_failure(plan, rec, work),
                 "sender-start": lambda: sender_start_failure(plan, rec, work), "joins": worker_limits,
                 "boundaries": boundary_controls, "sequence": sequence_failure}
        evidence = cases[a.case]()
        record = {"status": "CONTROL CAUGHT", "case": a.case, "evidence": evidence}
    except GateError as err:
        record = err.record
    write_record(work/"control.json", record)
    print(record["status"], record.get("check", a.case))
    raise SystemExit(0 if record["status"] == "CONTROL CAUGHT" else 1)
