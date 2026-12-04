"""Verify archive member identity and the classification of non-executable image ranges."""
import re
from bisect import bisect_left
from assembly import mismatch_bytes
from pathlib import Path
from image import decoded_lines, COFF, agree, agree_selection, checked_file, digest, require, span, terminator, table_rows, frontier


def archive_rows(raw, limit=200_000):
    return frontier(_archive_members(raw), limit, "archive members")


def _archive_members(raw):
    off = 8
    while off < len(raw):
        header = span(raw, off, 60, "archive header")
        require(header[58:] == b"\x60\n", "archive member trailer")
        field = header[48:58].strip()
        require(field.isdigit(), "archive member size", offset=off+48)
        size = int(field)
        require(size <= len(raw) - off - 60, "archive member", offset=off+60, size=size)
        end = off + 60 + size + (size % 2)
        require(end <= len(raw), "archive member alignment", offset=off+60+size)
        value = raw[off+60:off+60+size]
        require(header[:16].isascii(), "archive name encoding", offset=off)
        key = header[:16].decode("ascii").strip()
        yield off, key, value
        off = end


def imported_members(archive, parts):
    path = Path(archive["path"]).resolve()
    pattern = re.compile(r"(.+\.a)\(([A-Za-z_0-9.-]+)\)")
    names = set()
    for part in parts:
        owner = part["owner"]
        m = pattern.fullmatch(owner)
        if m:
            agree(str(Path(m[1]).resolve()), str(path), "contributing import archive", owner=owner)
            names.add(m[2])
    require(names, "empty import archive inventory")
    raw = checked_file(archive)
    require(raw[:8] == b"!<arch>\n", "GNU ar archive signature")
    found = {}
    code_members = {}
    longs = b""
    for off, key, value in archive_rows(raw):
        if key == "//":
            longs = value
        elif key not in {"/", "/SYM64/"}:
            if key.startswith("/"):
                index = int(key[1:])
                stop = terminator(longs, index, len(longs), b"/\n", 1024, "GNU long member name", ascii_payload=True)
                require(0 <= index < stop, "GNU long member name", index=index)
                key = longs[index:stop].decode("ascii")
            else:
                key = key.rstrip("/")
            if key in names:
                require(key not in found, "ambiguous selected archive member", member=key)
                found[key] = {"member": key, "archive_offset": off+60, "bytes": len(value), "sha256": digest(value)}
                coff = COFF(value)
                if coff.sections.get(".text", {}).get("bytes"):
                    code_members[key] = coff
    agree(sorted(found), sorted(names), "all selected archive members")
    return list(found.values()), code_members


def fixture_literal(pe, line, words):
    match = re.fullmatch(r"\s+0x([0-9a-f]+)\s+0x4\s+LONG 0x([0-9a-f]+)\s*", line)
    if not match:
        return None
    rva = int(match[1], 16) - pe.base
    require(rva not in words, "duplicate linker literal", rva=rva)
    value = int(match[2], 16) & 0xffffffff
    words[rva] = value
    for sec in pe.sections:
        start = sec["rva"]
        if sec["name"] in {".rdata", ".data", ".bss"} and start <= rva < start+sec["size"]:
            mismatch_bytes(pe.read(rva, 4), value.to_bytes(4, "little"), sec["name"], rva, "map LONG value", start)
            break
    return rva


class FixtureMapChecks:
    """Settle each fixture map line against the already bound image and link receipt."""
    def __init__(self, pe, modules, cwd, inputs):
        self.pe = pe
        self.modules = modules
        self.cwd = cwd
        self.inputs = inputs
        self.load_index = 0
        self.words = {}
        self.owned = {name:set() for name in modules}
        self.synthetic = {(name, *pe.dirs[i]) for name, i in ((".edata", 0), (".reloc", 5)) if pe.dirs[i][1]}
        self.data_sections = [(s, []) for s in pe.sections if s["name"] in {".data", ".rdata", ".bss"}]

    def interval(self, start, size, owner=None):
        for sec, spans in self.data_sections:
            end = sec["rva"]+sec["size"]
            if not sec["rva"] <= start < end:
                continue
            if owner is not None:
                require(owner in self.modules, "unclassified data contributor", owner=owner)
            at = bisect_left(spans, (start,))
            require(start+size <= end and (at == 0 or spans[at-1][1] <= start), "data range overlap", section=sec["name"], rva=start)
            if at < len(spans):
                require(start+size <= spans[at][0], "data range overlap", section=sec["name"], rva=spans[at][0])
            spans.insert(at, (start, start+size))
            break

    def admit(self, line, load, part):
        if load is not None and load != "dll stuff":
            path = str((self.cwd/load).resolve())
            expected = self.inputs[self.load_index]["path"] if self.load_index < len(self.inputs) else None
            agree(path, expected, "positive linker input inventory", index=self.load_index)
            self.load_index += 1
        if part is not None and part["section"] != "*fill*":
            name, owner = part["section"], part["owner"]
            if owner == "dll stuff":
                key = name, part["rva"], part["size"]
                if key not in self.synthetic:
                    agree_selection(list(key), None, "GNU synthetic contributions bind exact PE directories")
                self.synthetic.remove(key)
            if owner in self.owned:
                seen = self.owned[owner]
                if name in seen:
                    agree(len(seen)+1, len(seen), "duplicate object contribution", object=owner)
                seen.add(name)
            self.interval(part["rva"],part["size"],owner)
        literal = fixture_literal(self.pe, line, self.words)
        if literal is not None:
            self.interval(literal, 4)


def data_inventory(pe, parts, map_data, modules, long_words=None):
    if long_words is None:
        long_words = {}
        for line in decoded_lines(map_data, "utf-8"):
            fixture_literal(pe, line, long_words)
    evidence = []
    for sec in pe.sections:
        if sec["flags"]&0x20000000:
            require(not sec["flags"]&0x80000000, "writeable and executable main section", section=sec["name"])
            continue
        name = sec["name"]
        start = sec["rva"]
        end = start+sec["size"]
        if name in {".edata", ".idata", ".reloc"}:
            index = {".edata": 0, ".idata": 1, ".reloc": 5}[name]
            agree(pe.dirs[index], (start, sec["size"]), "directory exactly covers section", section=name)
            evidence.append({"section": name, "class": {0: "linked export table", 1: "import descriptors, names and slots", 5: "base relocation blocks"}[index],
                             "rva": start, "size": end-start, "sha256": digest(pe.mapped_section(sec))})
            continue
        require(name in {".rdata", ".data", ".bss"}, "unclassified data section", section=name)
        sub = []
        for record in parts:
            if start <= record["rva"] < end:
                require(record["owner"] in modules, "unclassified data contributor", owner=record["owner"])
                role = modules[record["owner"]]["role"]
                sub.append({"class": role+" data", "rva": record["rva"], "size": record["size"], "object": record["owner"]})
        for rva, v in long_words.items():
            if start <= rva < end:
                mismatch_bytes(pe.read(rva, 4), v.to_bytes(4, "little"), name, rva, "map LONG value", start)
                sub.append({"class": "linker LONG", "rva": rva, "size": 4, "value": v})
        at = start
        for row in sorted(sub, key=lambda s:s["rva"])+[{"rva": end, "size": 0}]:
            require(at <= row["rva"] <= row["rva"]+row["size"] <= end, "data range overlap", section=name, rva=row["rva"])
            gap = row["rva"]-at
            if gap:
                require(gap <= 31 and pe.mapped_section(sec)[at-start:at-start+gap] == bytes(gap),
                        "unclassified data gap", section=name, rva=at, size=gap)
                evidence.append({"section": name, "class": "zero alignment", "rva": at, "size": gap})
            if row["size"]:
                evidence.append({"section": name, **row})
            at = row["rva"]+row["size"]
    return evidence


def virtual_extents(pe):
    """Describe all bytes of the main image's virtual allocation, including alignment."""
    a = pe.section_alignment
    require(a >= 4096 and a&(a-1) == 0 and a <= 65536, "unsupported main image section alignment", alignment=a)
    rounded = lambda n:(n+a-1)//a*a
    ranges = [{"section": "headers", "rva": 0, "content": pe.headers, "padding": rounded(pe.headers)-pe.headers}]
    for sec in pe.sections:
        start = sec["rva"]
        n = sec["size"]
        require(n > 0 and start%a == 0, "unexpected main section alignment", section=sec["name"])
        end = start+rounded(max(n, sec["raw_size"]))
        ranges.append({"section": sec["name"], "rva": start, "content": n, "padding": end-start-n})
    at = 0
    for item in ranges:
        agree(item["rva"], at, "unknown hole or overlap in virtual allocation", section=item["section"])
        at += item["content"]+item["padding"]
    agree(at, pe.size, "virtual extents / SizeOfImage")
    return ranges


def file_layout(pe):
    """All raw bytes are either mapped content, identified zero padding, or named file metadata."""
    layout = [{"class": "PE headers", "offset": 0, "bytes": pe.headers}]
    end = pe.headers
    for sec in sorted((s for s in pe.sections if s["raw_size"]), key=lambda s:s["raw"]):
        start = sec["raw"]
        n = sec["raw_size"]
        agree(start, end, "unexpected file gap/overlap", section=sec["name"])
        used = min(n, sec["size"])
        layout.append({"class": "section content", "section": sec["name"], "offset": start, "bytes": used})
        pad = pe.data[start+used:start+n]
        require(not any(pad), "nonzero unclassified raw padding", section=sec["name"])
        if pad:
            layout.append({"class": "zero file alignment", "section": sec["name"], "offset": start+used, "bytes": len(pad)})
        end = start+n
    if pe.symbol_count or pe.symbol_offset:
        agree(pe.symbol_offset, end, "COFF symbols follow raw sections")
        for _ in table_rows(pe.symbol_count, 200_000, "linked image COFF symbols", [(pe.data, pe.symbol_offset, 18)]):
            pass
        symbytes = 18*pe.symbol_count
        st = end+symbytes
        size = int.from_bytes(span(pe.data, st, 4), "little")
        require(size >= 4, "COFF string table size")
        span(pe.data, st, size)
        layout.append({"class": "nonmapped COFF symbols", "offset": end, "bytes": symbytes})
        layout.append({"class": "nonmapped COFF strings", "offset": st, "bytes": size})
        end = st+size
    agree(end, len(pe.data), "unclassified file suffix")
    return {"raw": layout, "virtual": virtual_extents(pe)}
