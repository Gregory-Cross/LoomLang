"""R1C data-only regression controls for the M2 planning census.

Call run with the M2 census function and the same five inputs used by that
function. No executable runs and no source, map or object is changed on disk.
"""
from contextlib import redirect_stdout, redirect_stderr
import io
import json
import re


WORDS = ("MATCH", "MISMATCH", "CAPPED", "INCOMPLETE", "ATTESTED", "VERDICT")
FORBIDDEN = re.compile(r"MATCH|CAPPED|INCOMPLETE|ATTESTED|VERDICT|\b(?:PASS|FAIL|ERROR|OK|STATUS)\b", re.I)


def run(census, mode, image_bytes, map_bytes, disassembly, units):
    results = []
    space = b"\t.space 240"
    assert units["program"][0].splitlines()[6] == space

    def probe(name, unit, stage, *, assembly=None, listing=disassembly, mapping=map_bytes):
        changed = units.copy()
        if assembly is not None:
            changed[unit] = assembly, units[unit][1]
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            report = census(mode, image_bytes, mapping, listing, changed)
        assert not out.getvalue() and not err.getvalue()
        assert not FORBIDDEN.search(json.dumps(report, ensure_ascii=False))
        [item] = [r for r in report["refusals"] if (r["unit"], r["stage"]) == (unit, stage)]
        assert type(item["line"]) is int
        if assembly is not None:
            assert any(r["unit"] == "child" and r["stage"] == "control_edges"
                       for r in report["refusals"])
            assert "control_edges" in report["stages"]["live"]["attempted"]
            assert "compare_source" in report["stages"][unit]["blocked_by"]
        results.append((name, item))
        return item

    def replace(unit, before, after):
        original = units[unit][0]
        assert before in original
        return original.replace(before, after, 1)

    def conflict(symbol):
        return b" 0x140001000 " + symbol + b"\n 0x140001001 " + symbol + b"\n"

    maps = conflict(b"repeated")
    item = probe("map row", "image", "map", mapping=maps)
    assert item["line"] == 2 and item["raw_text"] == maps.splitlines()[1].decode("ascii")
    for word in WORDS:
        token = word.encode("ascii")
        raw = b"\t" + token
        asm = replace("program", space, raw)
        listing = b"0000000140001000: " + token + b"\r\n"
        maps = conflict(token)
        for number, text, entry in [
            (7, raw, probe("assembly " + word, "program", "collect", assembly=asm)),
            (1, listing[:-2], probe("decoder " + word, "image", "decode", listing=listing)),
            (2, maps.splitlines()[1], probe("map " + word, "image", "map", mapping=maps)),
        ]:
            assert entry["line"] == number and entry["raw_text"] == {"utf8_hex": text.hex()}

    bad = b'\t.ascii "\\x"'
    item = probe("bad escape", "program", "collect", assembly=replace("program", space, bad))
    assert item["check"] == "SyntaxError"
    assert (item["line"], item["rva"], item["raw_text"]) == (7, 102432, bad.decode("ascii"))

    def deferred(unit, before, after, line, address):
        listing = replace(unit, before, after)
        expected = after.splitlines()[0].decode("ascii")
        entries = []
        for suffix in (b"", b'\n\t.file\t"another.c"\n', b'\n\t.text\n'):
            entry = probe("deferred " + unit + " " + str(len(entries)), unit, "collect",
                          assembly=listing + suffix)
            assert entry["check"] == "unresolved assembly expression"
            assert entry["line"] == line and entry["raw_text"] == expected
            assert entry["rva"] is not None
            if address is not None:
                assert entry["rva"] == address
            entries.append(entry)
        assert entries[0] == entries[1] == entries[2]

    deferred("program", space, b"\t.quad missing_label\r\n\t.space 232", 7, 102432)
    deferred("m1_admission", b"\tje\t.L2", b"\tje\tmissing_label", 24, None)
    return results
