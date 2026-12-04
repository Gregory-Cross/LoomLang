"""Finite boundary controls for the piece 5 reader and receipt checks."""
import argparse
import io
import json
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import launcher
import provenance
import wire
from assembly import assembly, dump_rows
from image import PE, GateError, agree, blob, check_coordinate, table_rows, span, terminator
from linkdata import archive_rows
from machine import link_map
from mapped import module_handles, resolved_import
from provenance_controls import coordinate_trials, schedule_states


def controls(work, explore):
    rows = []

    def observe(name, size, expected, action):
        try:
            action()
            status, check = "COMPLETE", None
        except GateError as err:
            status, check = err.record["status"], err.record["check"]
        agree(status, expected, "frontier control", family=name, size=size, observed_check=check)
        rows.append(dict(family=name, size=size, status=status, check=check))

    for width in (2, 4, 8, 18, 20, 40):
        for tail in (width - 1, width, width + 1):
            data = bytes(2 * width + tail)
            observe(f"record/{width}", tail, "INCOMPLETE" if tail < width else "CAPPED",
                    lambda: list(table_rows(3, 2, "record count", [(data, 0, width)])))
        observe(f"record/{width}", 0, "COMPLETE",
                lambda: list(table_rows(2, 2, "record count", [(bytes(2*width), 0, width)])))
    for tail in (1, 2, 3):
        observe("parallel export tables", tail, "INCOMPLETE" if tail == 1 else "CAPPED",
                lambda: list(table_rows(3, 2, "export names", [(bytes(12), 0, 4), (bytes(4+tail), 0, 2)])))
    for marker, budget in ((b"\0", 1025), (b"/\n", 1024)):
        for size in (budget-1, budget, budget+1):
            raw = b"!" + b"a" * (size-len(marker)) + marker
            observe(f"terminator/{len(marker)}", size, "COMPLETE" if size <= budget else "CAPPED",
                    lambda: terminator(raw, 1, len(raw), marker, budget, "name"))
        raw = b"a" * (budget - 1) + marker[:1] if len(marker) > 1 else b"a" * budget
        observe(f"unterminated/{len(marker)}", len(raw), "INCOMPLETE",
                lambda: terminator(raw, 0, len(raw), marker, budget, "name"))
    def member(data):
        return (b"a/".ljust(48) + str(len(data)).encode().ljust(10) + bytes([96, 10]) +
                data + b"\n" * (len(data) % 2))
    prefix = b"!<arch>\n" + member(b"")
    for payload in (b"", b"A", b"AB"):
        next_row = member(payload)
        for delta, tail in ((-1, next_row[:-1]), (0, next_row), (1, next_row+b"x")):
            observe(f"archive/{len(payload)}", len(tail), "INCOMPLETE" if delta < 0 else "CAPPED",
                    lambda: list(archive_rows(prefix+tail, limit=1)))
    observe("archive exhausted", len(prefix), "COMPLETE", lambda: list(archive_rows(prefix, limit=1)))
    for size in (2047, 2048, 2049, 2055, 2056, 2057):
        observe("module handles", size, "CAPPED" if size >= 2056 else "COMPLETE" if size == 2048 else "INCOMPLETE",
                lambda: list(module_handles(size, 8, range(1, 258), 256)))
    def listing(n, split):
        first = n-1 if split else n
        raw = b"0000000000001000: " + b" ".join([b"90"]*first) + b"  nop\n"
        return raw + (b"    90\n" if split else b"")
    for n in (14, 15, 16):
        for split in (False, True):
            observe("instruction continuation" if split else "instruction first line", n,
                    "CAPPED" if n > 15 else "COMPLETE", lambda: dump_rows(listing(n, split), 0))
    for n in (199999, 200000, 200001):
        status = "CAPPED" if n > 200000 else "COMPLETE"
        observe("disassembly lines", n, status, lambda: dump_rows(listing(1, False) + b"\n"*(n-1), 0))
        observe("assembly lines", n, status, lambda: assembly(b"\n"*n, {}))
        observe("map lines", n, status, lambda: link_map(b"\n"*n, 0))
        observe("JSON nodes", n, status, lambda: wire.exact_doc(b'{"x":['+b','.join([b"0"]*(n-2))+b']}'))
    # Exercise tokenizer boundaries without resolving 200,000 duplicate host paths.
    baseline_bound = provenance.frontier
    def small_field_budget(n, limit, label):
        return baseline_bound(n, 3 if label == "fixture dependency paths" else limit, label)
    with patch.object(provenance, "frontier", small_field_budget):
        for n in (2, 3, 4):
            observe("dependency fields, limit 3", n, "CAPPED" if n > 3 else "COMPLETE",
                    lambda: provenance.dependency_paths(b"x.s:" + b" x"*n, work, "x"))
    for n in (23, 24, 25):
        data = bytes(n)
        p = work / ("extent-" + str(n))
        p.write_bytes(data)
        observe("file byte budget 24", n, "CAPPED" if n > 24 else "COMPLETE", lambda: blob(p, 24))
        observe("required span 24", n, "INCOMPLETE" if n < 24 else "COMPLETE", lambda: span(data, 0, 24))
        with patch.object(launcher, "LIMIT", 24):
            drainer = launcher.Drainer(io.BytesIO(data))
            drainer.run()
            agree([len(drainer.data), drainer.capped, drainer.error], [min(n, 24), n > 24, None], "stream frontier")
            rows.append(dict(family="stream byte budget 24", size=n, status="CAPPED" if drainer.capped else "COMPLETE"))
    for n in (199999, 200000, 200001):
        # Same enumerator used by the six-schedule control; an actual next state is required.
        def successor(i):
            if i + 1 < n:
                yield 1, i + 1
        observe("state search limit 200000", n, "CAPPED" if n > 200000 else "COMPLETE",
                lambda: sum(1 for _ in schedule_states(0, successor, 200_000)))
    for name, good in (("command", 0), ("input_index", 1), ("difference_path", [0, "path", 1]),
                       ("file_offset", 0), ("range_start_rva", 4096), ("rva", 4097), ("offset", 1),
                       ("index", 2048), ("size", 20), ("line", 1), ("actual_byte", 0),
                       ("expected_byte", 1), ("operand", [1, 0]), ("count", 2)):
        check_coordinate(good, good, name)
        for kind, wrong in coordinate_trials(good):
            observe("coordinate/"+name+"/"+kind, wrong, "MISMATCH", lambda: check_coordinate(wrong, good, name))
    for wrong in (False, 0.0):
        observe("structural identity", type(wrong).__name__, "MISMATCH",
                lambda: agree({"list": [wrong]}, {"list": [0]}, "nested numeric kind"))
    agree({"has_value": False}, {"has_value": False}, "genuine Boolean")
    # The declared directory stays fixed. All descriptors, names and words use
    # production PE.values/read/offset on an inert byte buffer.
    import struct
    for backed in (40979, 40980, 40981):
        image = PE.__new__(PE)
        prefix = bytearray(4096)
        prefix[1152:1160] = b"ctl.dll\0"
        descriptor = struct.pack("<IIIII", 1536, 0, 0, 1152, 1792)
        image.data = bytes(prefix) + (descriptor * 2050)[:backed]
        image.headers = 512
        image.sections = [{"rva": 4096, "raw": 4096, "raw_size": backed, "size": max(40980, backed)},
                          {"rva": 1024, "raw": 1024, "raw_size": 2048, "size": 2048}]
        image.dirs = [(0, 0), (4096, 40980)]
        observe("file-backed PE descriptor", backed, "INCOMPLETE" if backed < 40980 else "CAPPED", image.imports)
    class ImportSlots:
        dirs = [(0, 0), (64, 60)]

        def __init__(self, count):
            self.count = count

        def values(self, rva, fmt):
            if fmt == "<IIIII":
                base = {64: 100000, 84: 200000}.get(rva, 0)
                return (base, 0, 0, 1, base) if base else (0, 0, 0, 0, 0)
            base = 100000 if rva < 200000 else 200000
            length = 4096 if base == 100000 else self.count - 4096
            return ((1 << 63) if (rva-base)//8 < length else 0,)

        def read(self, rva, width):
            return bytes(width)

        def name(self, rva):
            return "ctl.dll"

    for count in (8191, 8192, 8193):
        observe("total import slots", count, "CAPPED" if count > 8192 else "COMPLETE",
                lambda: PE.imports(ImportSlots(count)))
    for wrong in (False, -1, 0.5, "0", 256):
        observe("index for physical byte", wrong, "INCOMPLETE", lambda: span(bytes(2), wrong, 1))
    # Non-program fields are transported losslessly. A Boolean must never
    # compare equal to an integer in the graph or turn into one on the wire.
    subject = b'{"program":{"n":0}}'
    observe("program Boolean", 0, "MISMATCH",
            lambda: wire.m1_offer(b'{"program":{"n":false}}', subject, "ordinary"))
    raw, _ = wire.m1_offer(b'{"program":{"n":0},"extra":false}', subject, "ordinary")
    agree(json.loads(raw)["extra"], False, "Boolean transport preserves JSON kind")
    class RelocationBlock:
        def __init__(self, payload, physical):
            self.data = bytes(8) + payload[:physical]
            self.dirs = [(0, 0)] * 5 + [(0, 8 + len(payload))]
            self.block_size = 8 + len(payload)

        def values(self, rva, fmt):
            return 0, self.block_size

        def read(self, rva, size):
            return span(self.data, rva, size)

        def section(self, rva, size):
            return {"flags": 0}

    import image as reader
    with patch.object(reader, "MAX_STATES", 2):
        for entries in (1, 2, 3):
            payload = b"".join(struct.pack("<H", 0xa000+i) for i in range(entries))
            observe("relocation places, limit 2", entries, "CAPPED" if entries > 2 else "COMPLETE",
                    lambda: PE.relocations(RelocationBlock(payload, len(payload))))
        observe("short relocation word", 5, "INCOMPLETE",
                lambda: PE.relocations(RelocationBlock(payload, 5)))
    class ForwardTable:
        def __init__(self, entries):
            self.entries = entries

        def exports(self):
            return self.entries

        def section(self, rva):
            return {"flags": 0x20000000}

    for count in (15, 16, 17):
        symbols = {str(i): "ctl."+str(i+1) for i in range(count-1)}
        symbols[str(count-1)] = 128
        modules = {"ctl.dll": (ForwardTable(symbols), {"base": 4096})}
        observe("forwarded symbols", count, "CAPPED" if count > 16 else "COMPLETE",
                lambda: resolved_import(modules, "ctl.dll", "0"))
    modules = {"ctl.dll": (ForwardTable({1: 128}), {"base": 4096})}
    observe("Boolean export ordinal", True, "INCOMPLETE", lambda: resolved_import(modules, "ctl.dll", True))
    for n in (7_999_999, 8_000_000, 8_000_001):
        observe("wire document byte extent", n, "CAPPED" if n > 8_000_000 else "COMPLETE",
                lambda: wire.exact_doc(b"{}"+b" "*(n-2)))
    for reference in (False, -1, 0.0, [0, True]):
        try:
            check_coordinate(reference, reference, "invalid reference")
        except ValueError:
            rows.append(dict(family="invalid reference coordinate", size=reference, status="INVALID REFERENCE"))
        else:
            raise AssertionError("invalid reference coordinate accepted")
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("new_workdir", type=Path)
    cli.add_argument("--bounded-module-dir", type=Path, required=True)
    args = cli.parse_args()
    sys.path.insert(0, str(args.bounded_module_dir.resolve(strict=True)))
    from bounded import explore
    args.new_workdir.mkdir(parents=True, exist_ok=False)
    observations = controls(args.new_workdir, explore)
    with (args.new_workdir / "result.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump({"status": "PASS", "observations": observations}, f, indent=2)
        f.write("\n")
    print(len(observations), "boundary observations")
