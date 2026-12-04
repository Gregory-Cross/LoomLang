"""Ordered-prefix tests using inert data and the control fixture's read-only artifacts."""
import argparse
import io
import itertools
import json
import struct
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import assembly
import image
import launcher
import linkdata
import machine
import mapped
import provenance
import provenance_controls
import wire
from frontier import GateError, frontier
from image import PE, COFF, agree, require, span


class ProbeFinished(Exception):
    pass


def four(family, module, label, action):
    """Let the actual caller examine each admitted item before its next read.

    Candidates come from the caller's own reader. The next case with three
    readable items proves that the suffix exists even when a gap is injected.
    """
    results = []
    for scenario, hole, expected in (("first unreadable", 0, "INCOMPLETE"),
                                     ("middle unreadable", 1, "INCOMPLETE"),
                                     ("exact bound", None, "EXHAUSTED"),
                                     ("one over", None, "CAPPED")):
        reads, admitted = [], []
        observed = {}

        def intercept(items, limit, check, **options):
            if check != label:
                return frontier(items, limit, check, **options)

            def candidates():
                length = 2 if scenario == "exact bound" else 3
                for i, item in enumerate(itertools.islice(items, length)):
                    reads.append(i)
                    if i == hole:
                        raise GateError("INCOMPLETE", "injected unreadable candidate", position=i)
                    yield item

            def measured():
                try:
                    for item in frontier(candidates(), 2, check, **options):
                        admitted.append(len(admitted))
                        yield item
                except GateError as error:
                    observed.update(error.record)
                    if scenario == "exact bound" and options.get("missing") == error.record["check"]:
                        observed["enumeration"] = "EXHAUSTED"
                else:
                    observed["status"] = "EXHAUSTED"
                raise ProbeFinished
            return measured()

        with patch.object(module, "frontier", intercept):
            try:
                action()
            except ProbeFinished:
                pass
        effective = observed.get("enumeration", observed.get("status"))
        agree(effective, expected, "order disposition", family=family, scenario=scenario)
        agree(reads, list(range(hole+1 if hole is not None else 2 if scenario == "exact bound" else 3)),
              "source reads stop at first failure", family=family)
        agree(admitted, list(range(hole if hole is not None else 2)), "examined prefix", family=family)
        results.append(dict(family=family, search=label, scenario=scenario, reads=reads,
                            examined=admitted, observed=observed))
    return results


def export_image(count, gap=None):
    """Sparse inert reader input. All row addresses use PE.offset/section/read."""
    af = 1179648
    header = struct.pack("<IIHHIIIIIII", 0, 0, 0, 0, 0, 1, count, 0, af, 0, 0)
    extent = 65537
    pe = PE.__new__(PE)
    pe.data = header + bytes(4*extent)
    pe.headers = 0
    pe._exports = None
    pe.dirs = [(4096, 40)]
    pe.sections = [dict(rva=4096, size=40, raw=0, raw_size=40)]
    for lo, hi in ([(0, extent)] if gap is None else [(0, gap), (gap+1, extent)]):
        if lo != hi:
            pe.sections.append(dict(rva=af+4*lo, size=4*(hi-lo), raw=40+4*lo, raw_size=4*(hi-lo)))
    return pe


def named_exports():
    base = 4096
    data = bytearray(320)
    struct.pack_into("<IIHHIIIIIII", data, 0, 0, 0, 0, 0, 0, 1, 4, 4, base+64, base+96, base+128)
    for i in range(4):
        struct.pack_into("<I", data, 64+4*i, 8192+i)
        struct.pack_into("<I", data, 96+4*i, base+160+4*i)
        struct.pack_into("<H", data, 128+2*i, i)
        data[160+4*i:162+4*i] = bytes([65+i, 0])
    pe = PE.__new__(PE)
    pe.headers, pe._exports, pe.dirs = 0, None, [(base, 40)]
    pe.data = bytes(data)
    pe.sections = [dict(rva=base, size=len(data), raw=0, raw_size=len(data))]
    return pe


class ImportRows:
    dirs = [(0, 0), (32, 80)]

    def values(self, rva, fmt):
        if fmt == "<IIIII":
            i = (rva-32)//20
            base = 1000*(1+i)
            return (base, 0, 0, 16, base) if i < 3 else (0,)*5
        return (1 << 63 if rva % 1000 < 32 else 0,)

    def name(self, rva):
        return "control.dll"

    def read(self, rva, size):
        return bytes(size)


class RelocRows:
    def __init__(self, prefix_blocks, tail, missing=0, gap=None):
        block = b"".join(struct.pack("<H", 0xa000+i) for i in range(4000))
        body = bytearray()
        for k in range(prefix_blocks):
            body.extend(struct.pack("<II", k*4096, 8+len(block)) + block)
        body.extend(struct.pack("<II", prefix_blocks*4096, 8+2*tail) + block[:2*tail])
        self.dirs = [(0, 0)]*5 + [(0, len(body))]
        self.data = bytes(body[:len(body)-missing])
        self.gap = gap

    def read(self, pos, width):
        require(self.gap is None or not (pos <= self.gap < pos+width), "unreadable relocation word", offset=pos)
        return span(self.data, pos, width, "relocation backing")

    def values(self, pos, fmt):
        return struct.unpack(fmt, self.read(pos, struct.calcsize(fmt)))

    def section(self, pos, width):
        require(0 <= pos and pos+width <= 52*4096, "relocation destination")


def outcome(action):
    try:
        value = action()
        return {"status": "EXHAUSTED", "count": len(value)}
    except GateError as error:
        return error.record


def provider_controls(pe_data, obj_data, commands):
    """Exercise the readers themselves while leaving the budget helper untouched."""
    observations = []

    def check(family, fault_item, action, reason, **where):
        r = outcome(action)
        agree(r["status"], "INCOMPLETE", "provider disposition", family=family)
        agree(r["check"], reason, "provider reason", family=family)
        for key, value in where.items():
            agree(r[key], value, "provider position", family=family, field=key)
        observations.append({"family": family, "fault_item": fault_item, "observed": r})

    pe = PE(pe_data)
    nt, = struct.unpack_from("<I", pe_data, 60)
    opt, = struct.unpack_from("<H", pe_data, nt+20)
    sym, = struct.unpack_from("<I", obj_data, 8)
    fixed = [("PE section rows", pe_data, nt+24+opt, 40, lambda: PE(pe_data)),
             ("COFF sections", obj_data, 20, 40, lambda: COFF(obj_data)),
             ("COFF symbols", obj_data, sym, 18, lambda: COFF(obj_data)),
             ("linked symbols", pe_data, pe.symbol_offset, 18, lambda: linkdata.file_layout(pe))]
    real_span = image.span
    for name, data, base, width, action in fixed:
        for i in (0, 1):
            fault = base+i*width
            def selective(raw, offset, size, *args):
                if raw is data and offset == fault and size == width:
                    raise GateError("INCOMPLETE", "unreadable fixture span", offset=offset, size=size)
                return real_span(raw, offset, size, *args)
            with patch.object(image, "span", selective):
                agree(len(image.span(data, base+2*width, width)), width, "unchanged later backing")
                check(name, i, action, "unreadable fixture span", index=i, offset=fault)

    for field, offset, width in (("export name RVA", 96, 4), ("export ordinal", 128, 2)):
        for i in (0, 1):
            source = named_exports()
            gap = offset+i*width
            n = len(source.data)
            source.sections = [dict(rva=4096, raw=0, size=gap, raw_size=gap),
                               dict(rva=4096+gap+width, raw=gap+width, size=n-gap-width, raw_size=n-gap-width)]
            agree(len(source.read(4096+offset+2*width,width)),width,"later export component is backed")
            check(field, i, source.exports, "RVA outside declared section", index=i, rva=4096+gap)

    for field in ("descriptor", "lookup", "slot"):
        for i in (0, 1):
            source = ImportRows()
            base, width = (32,20) if field == "descriptor" else (1000,8)
            fault = base+i*width
            method = "read" if field == "slot" else "values"
            original = getattr(source,method)
            def selective(rva, fmt):
                if rva == fault:
                    raise GateError("INCOMPLETE","unreadable import field",rva=rva)
                return original(rva,fmt)
            with patch.object(source,method,selective):
                later = getattr(source,method)(base+2*width, 8 if field=="slot" else "<IIIII" if field=="descriptor" else "<Q")
                require(later,"later import field readable")
                check(field, i, lambda: PE.imports(source), "unreadable import field", rva=fault,index=i)

    member = b"x/".ljust(48)+b"0".ljust(10)+bytes([96,10])
    for i in (0, 1):
        members = [member]*4
        members[i] = member[:48]+b"?".ljust(10)+member[58:]
        check("archive member",i,lambda:list(linkdata.archive_rows(b"!<arch>\n"+b"".join(members),2)),
              "archive member size",index=i,offset=8+i*60+48)
        handles = [1,2,3,4]
        handles[i]=None
        check("module handle",i,lambda:list(mapped.module_handles(32,8,handles,2)),
              "unreadable module handle",index=i)
        parts = [b"\n"]*3
        parts[i] = b"\xff\n"
        lines = b"".join(parts)+b"\n"*200000
        for family, op in (("dump",lambda:assembly.dump_rows(lines,0)),
                           ("assembly",lambda:assembly.assembly(lines,{})),
                           ("map",lambda:machine.link_map(lines,0))):
            check(family+" line",i,op,"undecodable listing line",index=i,line=i+1)
        fields=[b"a",b"b",b"c",b"d"]
        fields[i]=b"#"
        check("dependency token",i,lambda:provenance.dependency_paths(b"x.s: "+b" ".join(fields),Path.cwd(),"x"),
              "unsupported GCC dependency path",index=i)
        inputs=list(commands)
        inputs[i]={"stage":"compile"}
        check("build command",i,lambda:provenance.schedule(inputs),"incomplete command row",index=i,command=i)

        class Stream:
            def __init__(self):
                self.blocks=[b"A",b"B",b"C",b"D"]
                self.position=0

            def read(self, size):
                if self.position==i:
                    raise OSError("fixture byte unavailable")
                p=self.position
                self.position+=1
                return self.blocks[p] if p < len(self.blocks) else b""
        stream=Stream()
        require(stream.blocks[2]==b"C","later stream byte exists")
        reader=launcher.Drainer(stream)
        reader.run()
        agree([reader.failure.record["status"],reader.failure.record["index"],len(reader.data)],
              ["INCOMPLETE",i,i],"stream stops at unavailable byte")
        observations.append(dict(family="child stream byte",fault_item=i,observed=reader.failure.record))
    return observations


def controls(build):
    pe_bytes = (build/"control.exe").read_bytes()
    obj = (build/"subject.o").read_bytes()
    commands = json.loads((build/"build.json").read_bytes())["commands"]
    archive = b"!<arch>\n" + 4*(b"a/".ljust(48)+b"0".ljust(10)+bytes([96, 10]))

    class Exports:
        def exports(self):
            return {"a":"m.b", "b":"m.c", "c":"m.d", "d":1}

        def section(self, rva):
            return {"flags": 0x20000000}

    modules = {"m.dll": (Exports(), {"base": 4096})}
    searches = [
        ("PE section rows", image, "PE section count", lambda: PE(pe_bytes)),
        ("COFF symbol slots", image, "COFF symbols", lambda: COFF(obj)),
        ("COFF sections", image, "COFF sections", lambda: COFF(obj)),
        ("linked COFF symbols", image, "linked image COFF symbols", lambda: linkdata.file_layout(PE(pe_bytes))),
        ("export addresses", image, "export addresses", lambda: named_exports().exports()),
        ("paired export names and ordinals", image, "export names", lambda: named_exports().exports()),
        ("import descriptors", image, "import descriptor scan", lambda: PE.imports(ImportRows())),
        ("import lookup words", image, "import thunks", lambda: PE.imports(ImportRows())),
        ("aggregate import slots", image, "total imports", lambda: PE.imports(ImportRows())),
        ("relocation places", image, "base relocations", lambda: PE.relocations(RelocRows(0, 4))),
        ("NUL windows", image, "string terminator scan", lambda: image.cstring(b"abcd\0", 0, 5)),
        ("archive name windows", image, "GNU long member name terminator scan",
         lambda: image.terminator(b"abcd/\n", 0, 6, b"/\n", 1024, "GNU long member name")),
        ("archive members", linkdata, "archive members", lambda: list(linkdata.archive_rows(archive))),
        ("module handles", mapped, "loaded module count", lambda: list(mapped.module_handles(32, 8, [1,2,3,4], 256))),
        ("forwarded exports", mapped, "export forwarding depth", lambda: mapped.resolved_import(modules, "m.dll", "a")),
        ("disassembly lines", image, "decoder lines", lambda: assembly.dump_rows(b"\n"*4, 0)),
        ("assembly source lines", image, "assembler source lines", lambda: assembly.assembly(b"\n"*4, {})),
        ("link map lines", image, "map lines", lambda: machine.link_map(b"\n"*4, 0)),
        ("JSON nodes", wire, "JSON nodes", lambda: wire.exact_doc(b'{"n":[0,1,2]}')),
        ("dependency tokens", provenance, "fixture dependency paths", lambda: provenance.dependency_paths(b"x.s: a b c d", build, "x")),
        ("build commands", provenance, "build command count", lambda: provenance.schedule(commands)),
        ("schedule states", provenance_controls, "fixture schedule exploration",
         lambda: list(provenance_controls.schedule_states(0, lambda n: [(1,n+1)] if n<4 else [], 5))),
        ("stream bytes", launcher, "child stream bytes", lambda: launcher.Drainer(io.BytesIO(b"abcd")).run()),
    ]
    observations = []
    for family, module, label, action in searches:
        observations.extend(four(family, module, label, action))

    exports = []
    for count in (65536, 65537):
        for gap in (0, 32768, None):
            pe = export_image(count, gap)
            agree(pe.read(1441792, 4), bytes(4), "separate nominal frontier is backed")
            r = outcome(pe.exports)
            if gap is None:
                agree(r["status"], "EXHAUSTED" if count == 65536 else "CAPPED", "dense export control")
            else:
                agree([r["status"],r["index"],r["rva"],r["size"]],
                      ["INCOMPLETE",gap,1179648+4*gap,4], "first unreachable export position")
            exports.append(dict(declared=count, gap=gap, nominal_frontier_rva=1441792, observed=r))

    places = []
    for tail, missing, status in ((0,0,"EXHAUSTED"),(1,1,"INCOMPLETE"),(1,0,"CAPPED"),
                                  (2,3,"INCOMPLETE"),(2,2,"CAPPED"),(2,1,"CAPPED"),(2,0,"CAPPED")):
        r = outcome(lambda: PE.relocations(RelocRows(50, tail, missing)))
        agree(r["status"], status, "relocation word before later truncated word")
        if status != "EXHAUSTED":
            agree(r["index"], 200000, "first unbudgeted relocation place")
        places.append(dict(prefix=200000, declared_tail_words=tail, backed_tail_bytes=2*tail-missing, observed=r))
    for index in (0,1):
        r = outcome(lambda: PE.relocations(RelocRows(0, 4, gap=8+2*index)))
        agree([r["status"], r["index"], r["offset"]], ["INCOMPLETE", index, 8+2*index], "relocation source hole")
        places.append(dict(prefix=0, gap_word=index, observed=r))
    return {"status":"PASS", "call_site_controls":observations, "exports":exports, "relocation_places":places,
            "provider_controls":provider_controls(pe_bytes,obj,commands)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("fixture_build", type=Path)
    cli.add_argument("new_result", type=Path)
    args = cli.parse_args()
    record = controls(args.fixture_build)
    with args.new_result.open("x", encoding="utf-8", newline="\n") as output:
        json.dump(record, output, indent=2)
        output.write("\n")
    print(len(record["call_site_controls"]), "call-site controls;", len(record["exports"]), "export and",
          len(record["relocation_places"]), "relocation outcomes")
