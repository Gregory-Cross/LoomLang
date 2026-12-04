"""Compare file-backed AMD64 exception, unwind and resource ranges."""

from bisect import bisect_left
from struct import Struct

from assembly import mismatch_bytes
from frontier import frontier
from image import MAX_STATES, natural, require


REGIONS = (".pdata", ".xdata", ".rsrc")
RUNTIME_FUNCTION = Struct("<III")
ADDR32NB = 3


def _input_region(name):
    for region in REGIONS:
        if name == region or name.startswith((region + ".", region + "$")):
            return region
    return None


def _directories(pe):
    directories = {}
    for index, key, section, minimum in (
        (2, "resource", ".rsrc", 16),
        (3, "exception", ".pdata", RUNTIME_FUNCTION.size),
    ):
        rva, size = pe.dirs[index]
        if rva or size:
            require(rva and size >= minimum and pe.section(rva, size)["name"] == section,
                    "production directory bounds", directory=key, rva=rva, size=size)
        directories[key] = {"rva": rva, "size": size}
    return directories


def admit_contribution(pe, part, sections, regions, destinations):
    name, owner, rva, size = (part[key] for key in ("section", "owner", "rva", "size"))
    if not (owner and natural(rva) and natural(size) and size):
        return
    key = (owner, name)
    # A repeated (owner, input section) does not determine a symbol address.
    destinations[key] = None if key in destinations else part
    region = _input_region(name)
    if region is not None:
        require(region in sections and pe.section(rva, size)["name"] == region,
                "production map contribution bounds", section=name, rva=rva, size=size, owner=owner)
        rows = regions[region]
        index = bisect_left(rows, rva, key=lambda row:row["rva"])
        if index:
            before = rows[index-1]
            require(before["rva"]+before["size"] <= rva, "overlapping production map contributions",
                    section=region, rva=rva, owner=owner)
        if index < len(rows):
            after = rows[index]
            require(rva+size <= after["rva"], "overlapping production map contributions",
                    section=region, rva=after["rva"], owner=after["owner"])
        rows.insert(index, part)


def _contributions(pe, parts, sections):
    regions = {name: [] for name in REGIONS}
    destinations = {}
    for part in frontier(parts, MAX_STATES, "production range map rows"):
        admit_contribution(pe, part, sections, regions, destinations)
    return regions, destinations


def _linked_bytes(part, objects, destinations, symbols):
    owner, name = part["owner"], part["section"]
    obj = objects.get(owner)
    source = obj.sections.get(name) if obj is not None else None
    if source is None:
        return "original COFF section unavailable"
    if destinations.get((owner, name)) is None:
        return "ambiguous COFF contribution"
    if len(source["bytes"]) != part["size"] or not source["flags"] & 0x40:
        return "COFF initialized data does not match map extent"

    end = 0
    out = bytearray(source["bytes"])
    for offset, kind, (symbol, section_index, value) in sorted(source["relocs"]):
        if kind != ADDR32NB:
            return "unsupported COFF relocation kind " + str(kind)
        if offset < end or offset + 4 > len(out):
            return "overlapping or truncated COFF relocation"
        end = offset + 4
        addend = int.from_bytes(out[offset:end], "little", signed=True)
        displacement = value + addend
        if section_index > 0:
            target = destinations.get((owner, obj.names.get(section_index)))
            if target is None or not 0 <= displacement <= target["size"]:
                return "unresolved COFF section-relative relocation target"
            address = target["rva"] + displacement
        elif section_index == 0 and symbol in symbols and value == 0:
            address = symbols[symbol] + addend
        else:
            return "unresolved COFF relocation symbol"
        if not 0 <= address < 1 << 32:
            return "COFF image-relative relocation overflow"
        out[offset:end] = address.to_bytes(4, "little")
    return bytes(out)


def _range(section, rva, size, classification, **evidence):
    return {"section": section["name"], "rva": rva,
            "file_offset": section["raw"] + rva - section["rva"], "size": size,
            "class": classification, **evidence}


def _gap(ranges, section, start, end, reason):
    if start < end:
        ranges.append(_range(section, start, end - start, "uncovered", reason=reason))


def _direct_ranges(pe, section, parts, symbols, objects, destinations):
    at = section["rva"]
    end = at + min(section["size"], section["raw_size"])
    ranges = []
    for part in parts:
        rva, size, owner = part["rva"], part["size"], part["owner"]
        if rva >= end:
            break
        _gap(ranges, section, at, rva, "no original COFF contribution")
        if rva + size > end:
            ranges.append(_range(section, rva, end - rva, "uncovered",
                                 owner=owner, reason="contribution extends beyond file bytes"))
            at = end
            break
        expected = _linked_bytes(part, objects, destinations, symbols)
        if isinstance(expected, str):
            ranges.append(_range(section, rva, size, "uncovered", owner=owner, reason=expected))
        else:
            mismatch_bytes(pe.read(rva, size), expected, section["name"], rva, owner)
            ranges.append(_range(section, rva, size, "coff-compared",
                                 owner=owner, object_section=part["section"], object_offset=0))
        at = rva + size
    _gap(ranges, section, at, end, "no original COFF contribution")
    return ranges


def _exception_inputs(parts, start, size, symbols, objects, destinations):
    """Collect the input records before the linker's global sort by function RVA."""
    at = start
    stop = start + size
    width = RUNTIME_FUNCTION.size
    records = []
    for part in parts:
        rva, length = part["rva"], part["size"]
        if rva + length <= start or rva >= stop:
            continue
        if rva != at or length % width or rva + length > stop:
            return "exception COFF contributions do not tile the directory"
        data = _linked_bytes(part, objects, destinations, symbols)
        if isinstance(data, str):
            return part["owner"] + ": " + data
        for offset in range(0, length, width):
            raw = data[offset:offset + width]
            begin, _, _ = RUNTIME_FUNCTION.unpack(raw)
            records.append((begin, raw, part, offset))
        at += length
    if at != stop:
        return "exception COFF contributions do not tile the directory"
    return sorted(records, key=lambda entry: entry[0])


def _exception_ranges(pe, section, parts, directory, symbols, objects, destinations):
    start, size = directory["rva"], directory["size"]
    end = section["rva"] + min(section["size"], section["raw_size"])
    ranges = []
    if not size:
        _gap(ranges, section, section["rva"], end, "no exception directory")
        return ranges
    width = RUNTIME_FUNCTION.size
    require(start % 4 == 0 and size % width == 0, "exception directory record alignment",
            rva=start, size=size)
    def image_rows():
        for i in range(size // width):
            rva = start + i * width
            raw = pe.read(rva, width)
            yield rva, raw
    expected = None
    _gap(ranges, section, section["rva"], start, "outside exception directory")
    last_end = 0
    for index, (rva, raw) in enumerate(frontier(image_rows(), MAX_STATES, "production exception records")):
        begin, stop, unwind = RUNTIME_FUNCTION.unpack(raw)
        require(last_end <= begin < stop and pe.section(begin, stop - begin)["flags"] & 0x20000000,
                "exception executable range or order", rva=rva, begin=begin, end=stop)
        require(unwind % 4 == 0 and pe.section(unwind, 4)["name"] == ".xdata",
                "exception unwind location", rva=rva, unwind_rva=unwind)
        pe.offset(unwind, 4)
        last_end = stop
        if expected is None:
            expected = _exception_inputs(parts, start, size, symbols, objects, destinations)
            if isinstance(expected, str):
                _gap(ranges, section, start, start + size, expected)
        if not isinstance(expected, str):
            _, reference, part, offset = expected[index]
            mismatch_bytes(raw, reference, section["name"], rva, part["owner"], start)
            ranges.append(_range(section, rva, width, "coff-compared", owner=part["owner"],
                                 object_section=part["section"], object_offset=offset,
                                 map_contribution_rva=part["rva"]))
    _gap(ranges, section, start + size, end, "outside exception directory")
    return ranges


def classify_ranges(pe, parts, symbols, objects):
    """Return on-disk byte evidence and uncovered ranges.

    The caller supplies independently bound map rows and original COFF objects,
    keyed by the exact map owner. Size fields are byte counts. A null RVA
    denotes file-only bytes and a null file offset denotes a virtual-only span.
    Directory addresses describe the image, and are checked for section bounds.
    """
    sections = {section["name"]: section for section in pe.sections if section["name"] in REGIONS}
    directories = _directories(pe)
    contributions, destinations = _contributions(pe, parts, sections)
    ranges = []
    for name, section in sections.items():
        if name == ".pdata":
            ranges.extend(_exception_ranges(pe, section, contributions[name], directories["exception"],
                                            symbols, objects, destinations))
        else:
            ranges.extend(_direct_ranges(pe, section, contributions[name], symbols, objects, destinations))
        size, raw_size = section["size"], section["raw_size"]
        if raw_size > size:
            ranges.append({"section": name, "rva": None, "file_offset": section["raw"] + size,
                           "size": raw_size - size, "class": "uncovered", "reason": "file-only section suffix"})
        elif size > raw_size:
            ranges.append({"section": name, "rva": section["rva"] + raw_size, "file_offset": None,
                           "size": size - raw_size, "class": "uncovered", "reason": "virtual-only section suffix"})
    return {"directories": directories, "ranges": ranges,
            "uncovered": [row for row in ranges if row["class"] == "uncovered"]}
