"""Read-only AMD64 PE/COFF facts used by the M1 comparison and launch gates."""
from collections import Counter
import codecs
import hashlib
import re
import json
import struct
import itertools
from frontier import GateError, frontier
from pathlib import Path

MAX_FILE = 128 * 1024 * 1024
MAX_STATES = 200_000


def require(test, check, **details):
    if not test:
        raise GateError("INCOMPLETE", check, **details)


def difference_path(actual, expected, *, coordinate=False):
    """Return None for exact agreement, otherwise the first path (possibly the root)."""
    if coordinate and (type(expected) in (bool, float) or type(expected) is int and expected < 0):
        raise ValueError("numeric reference coordinate must be a natural number")
    if type(actual) is not type(expected):
        return []
    if isinstance(expected, dict):
        for key, value in expected.items():
            if key not in actual:
                return [key]
            suffix = difference_path(actual[key], value, coordinate=coordinate)
            if suffix is not None:
                return [key, *suffix]
        return next(([key] for key in actual if key not in expected), None)
    if isinstance(expected, (list, tuple)):
        for i, (left, right) in enumerate(zip(actual, expected)):
            suffix = difference_path(left, right, coordinate=coordinate)
            if suffix is not None:
                return [i, *suffix]
        return None if len(actual) == len(expected) else [min(len(actual), len(expected))]
    return None if actual == expected else []


def agree(actual, expected, check, **details):
    path = difference_path(actual, expected)
    if path is not None:
        # A scalar compared with a different kind decides at the root.
        if not path and type(actual) is not type(expected) and (
                not isinstance(actual, (dict, list, tuple)) or not isinstance(expected, (dict, list, tuple))):
            actual, expected = _record_prefix(actual, expected, path)
        raise GateError("MISMATCH", check, actual=actual, expected=expected,
                        difference_path=path, **details)


def agree_selection(actual, expected, check, **details):
    """None denotes an absent selection. Preserve the first unpaired member."""
    if (actual is None) != (expected is None):
        raise GateError("MISMATCH", check, actual=actual, expected=expected,
                        difference_path=[], **details)
    agree(actual, expected, check, **details)


def _record_shape(value):
    """Show a container without consulting any of its contents."""
    if isinstance(value, dict):
        return {}
    if isinstance(value, list):
        return []
    if isinstance(value, tuple):
        return ()
    return value


def _record_prefix(actual, expected, path):
    if not path:
        if type(actual) is not type(expected):
            # The two kinds decide this comparison, including for scalar JSON values.
            def empty(value):
                return None if value is None else type(value)()
            return empty(actual), empty(expected)
        return _record_shape(actual), _record_shape(expected)
    key, *rest = path
    if isinstance(expected, dict):
        left, right = {}, {}
        for name in expected:
            if name == key:
                break
            left[name], right[name] = actual[name], expected[name]
        if key in actual and key in expected:
            left[key], right[key] = _record_prefix(actual[key], expected[key], rest)
        elif key in actual:
            left[key] = _record_shape(actual[key])
        else:
            right[key] = _record_shape(expected[key])
        return left, right
    left, right = list(actual[:key]), list(expected[:key])
    if key < len(actual) and key < len(expected):
        child, reference = _record_prefix(actual[key], expected[key], rest)
        left.append(child)
        right.append(reference)
    elif key < len(actual):
        left.append(_record_shape(actual[key]))
    else:
        right.append(_record_shape(expected[key]))
    if isinstance(expected, tuple):
        return tuple(left), tuple(right)
    return left, right


def agree_record(actual, expected, check, **details):
    """Compare fixed fields in reference order, with evidence through the first difference."""
    path = difference_path(actual, expected)
    if path is not None:
        actual, expected = _record_prefix(actual, expected, path)
        raise GateError("MISMATCH", check, actual=actual, expected=expected,
                        difference_path=path, **details)


def agree_file_identity(observed, expected, check, **where):
    """Compare device, file index and length, then the first extra field."""
    if not isinstance(observed, dict):
        agree_record(observed, expected, check, **where)
        return
    for name, reference in expected.items():
        if name not in observed:
            agree_record({}, {name: reference}, check, **where)
        agree_record({name: observed[name]}, {name: reference}, check, **where)
    for name in observed:
        if name not in expected:
            agree_record({name: observed[name]}, {}, check, **where)


def agree_items(actual, expected, check, **details):
    """Compare ordered records and report only the two decisive prefixes."""
    if type(actual) is not list:
        agree_record(actual, [], check, **details)
    if type(expected) is not list:
        agree_record([], expected, check, **details)
    agree_record(actual, expected, check, **details)


def agree_names(observed, required, check, **where):
    """Check the name inventory of a record as its members arrive."""
    if not isinstance(observed, dict):
        agree_record(observed, {}, check, **where)
    required = set(required)
    seen = set()
    for name in observed:
        if name not in required or name in seen:
            agree(sorted([*seen, name]), sorted(seen), check, **where)
        seen.add(name)
    agree_items(sorted(seen), sorted(required), check, **where)


def check_coordinate(actual, expected, check, **details):
    # The independently selected location defines a singleton admissible range.
    # This includes EOF/absent-element positions when the caller specifies them.
    path = difference_path(actual, expected, coordinate=True)
    if path is not None:
        raise GateError("MISMATCH", check, actual=actual, expected=expected,
                        difference_path=path, **details)


def natural(value):
    return type(value) is int and value >= 0


def bound(n, maximum, what):
    require(natural(n), what, actual=n, limit=maximum)
    if n > maximum:
        raise GateError("CAPPED", what, actual=n, limit=maximum)
    return n


def table_rows(count, limit, check, tables):
    """Read each component of a fixed-width row in column order."""
    def rows():
        for i in range(count):
            parts = []
            for source, base, width in tables:
                address = base + i * width
                raw = span(source, address, width) if isinstance(source, bytes) else source(address, width)
                require(len(raw) == width, "short table record", offset=address, size=width)
                parts.append(raw)
            yield tuple(parts)
    return frontier(rows(), limit, check)


_ASCII_BREAKS = re.compile(rb"\r\n|[\n\v\f\r\x1c-\x1e]")
_UTF8_BREAKS = re.compile(_ASCII_BREAKS.pattern + rb"|\xc2\x85|\xe2\x80[\xa8\xa9]")


def decoded_lines(data, encoding):
    """Frame ASCII and UTF-8 tool output one requested line at a time."""
    try:
        codec = codecs.lookup(encoding).name
    except (LookupError, ValueError):
        codec = None
    require(codec in ("ascii", "utf-8"), "unsupported text encoding", encoding=encoding)
    breaks = _ASCII_BREAKS if codec == "ascii" else _UTF8_BREAKS
    start = 0
    while start < len(data):
        end = breaks.search(data, start)
        stop = end.start() if end else len(data)
        yield data[start:stop].decode(codec)
        if end is None:
            return
        start = end.end()


def text_lines(data, encoding, limit, check):
    def lines():
        index = 0
        try:
            for line in decoded_lines(data, encoding):
                yield line
                index += 1
        except UnicodeDecodeError as error:
            raise GateError("INCOMPLETE", "undecodable listing line", line=index+1) from error
    return frontier(lines(), limit, check)


def blob(path, maximum=MAX_FILE):
    p = Path(path)
    with p.open("rb") as f:
        bound(p.stat().st_size, maximum, "file size: " + str(p))
        result = f.read(maximum + 1)
    bound(len(result), maximum, "file read")
    return result


def digest(value):
    return hashlib.sha256(value).hexdigest()


def checked_file(item):
    path = Path(item["path"])
    require(path.is_absolute(), "absolute bound path", path=str(path))
    data = blob(path)
    agree(len(data), item["bytes"], "bound file length", path=str(path))
    agree(digest(data), item["sha256"], "bound file SHA-256", path=str(path))
    return data


def read_json(data, *, object_pairs_hook=None):
    def unique(pairs):
        obj = {}
        for k, v in pairs:
            require(k not in obj, "duplicate JSON member", member=k)
            obj[k] = v
        return obj
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique if object_pairs_hook is None else object_pairs_hook)


def span(data, off, length, name="file span"):
    require(natural(off) and natural(length) and off <= len(data) and length <= len(data)-off, name,
            offset=off, size=length)
    return data[off:off+length]


def fields(data, fmt, offset):
    return struct.unpack(fmt, span(data, offset, struct.calcsize(fmt)))


def terminator(data, start, stop, marker, budget, label, *, ascii_payload=False):
    require(natural(start) and natural(stop) and start < stop <= len(data), label + " span", offset=start)
    width = len(marker)
    require(0 < width <= budget, "terminator width")
    positions = range(start, stop-width+1)
    for at in frontier(positions, budget-width+1, label+" terminator scan",
                       location=lambda i: {"offset": start, "candidate_offset": start+i},
                       missing="unterminated "+label):
        if data.startswith(marker, at):
            return at
        if ascii_payload:
            require(data[at] < 128, "non-ASCII "+label, offset=at)


def cstring(data, start, stop):
    at = terminator(data, start, stop, b"\0", 1025, "string", ascii_payload=True)
    return data[start:at].decode("ascii")


class PE:
    def __init__(self, data):
        self.data = data
        require(data[:2] == b"MZ", "DOS signature")
        nt, = fields(data, "<I", 60)
        require(span(data, nt, 4) == b"PE\0\0", "PE signature")
        machine, count, _, self.symbol_offset, self.symbol_count, opsize, _ = fields(data, "<HHIIIHH", nt+4)
        require(machine == 0x8664, "AMD64 image")
        opt = nt+24
        require(opsize >= 112 and fields(data, "<H", opt)[0] == 0x20b, "PE32+ optional header")
        self.entry, = fields(data, "<I", opt+16)
        self.image_base_offset = opt+24
        self.base, = fields(data, "<Q", self.image_base_offset)
        self.section_alignment, self.file_alignment = fields(data, "<II", opt+32)
        self.size, self.headers = fields(data, "<II", opt+56)
        bound(self.size, MAX_FILE, "mapped image size")
        require(0 < self.headers <= min(self.size, len(data)), "PE header length")
        n, = fields(data, "<I", opt+108)
        require(n <= 16 and 112+n*8 <= opsize, "PE directory count")
        self.dirs = [fields(data, "<II", opt+112+i*8) for i in range(n)]
        self.dirs.extend([(0, 0)]*(16-n))
        self.sections = []
        names = set()
        for (row,) in table_rows(count, 96, "PE section count", [(data, opt+opsize, 40)]):
            name, size, rva, rawsize, raw, _, _, _, _, flags = struct.unpack("<8sIIIIIIHHI", row)
            size = size or rawsize
            section = {"name": name.rstrip(b"\0").decode("ascii"), "rva": rva, "size": size,
                       "raw": raw, "raw_size": rawsize, "flags": flags}
            if size:
                require(self.headers <= rva and rva+size <= self.size, "mapped section bounds", section=section)
            if rawsize:
                require(raw >= self.headers, "section overlaps headers")
                span(data, raw, rawsize)
            require(section["name"] not in names, "ambiguous PE section names")
            names.add(section["name"])
            for key, length in (("rva","size"), ("raw","raw_size")):
                if section[length]:
                    for prior in self.sections:
                        if prior[length] and prior[key] < section[key]+section[length] and section[key] < prior[key]+prior[length]:
                            later = section if section[key] >= prior[key] else prior
                            raise GateError("INCOMPLETE", "overlapping PE sections", section=later["name"])
            self.sections.append(section)
        self.sections.sort(key=lambda s:s["rva"])
        self._exports = None

    def section(self, rva, n=1):
        require(natural(rva) and natural(n), "invalid RVA span", rva=rva, size=n)
        for sec in self.sections:
            if sec["rva"] <= rva and rva+n <= sec["rva"]+sec["size"]:
                return sec
        raise GateError("INCOMPLETE", "RVA outside declared section", rva=rva, size=n)

    def offset(self, rva, n):
        require(natural(rva) and natural(n),
                "invalid RVA span", rva=rva, size=n)
        if rva+n <= self.headers:
            return rva
        sec = self.section(rva, n)
        delta = rva-sec["rva"]
        require(delta+n <= sec["raw_size"], "RVA lacks file bytes", rva=rva, size=n)
        return sec["raw"]+delta

    def read(self, rva, n):
        return span(self.data, self.offset(rva, n), n)

    def values(self, rva, fmt):
        return struct.unpack(fmt, self.read(rva, struct.calcsize(fmt)))

    def name(self, rva):
        sec = self.section(rva)
        end = sec["raw"]+min(sec["size"], sec["raw_size"])
        return cstring(self.data, self.offset(rva, 1), end)

    def mapped_section(self, sec):
        n = min(sec["size"], sec["raw_size"])
        return self.data[sec["raw"]:sec["raw"]+n]+bytes(sec["size"]-n)

    def exports(self):
        if self._exports is not None:
            return self._exports
        table = {}
        start, size = self.dirs[0]
        if size:
            require(size >= 40, "export directory size")
            _, _, _, _, _, first, nf, nn, af, an, ao = self.values(start, "<IIHHIIIIIII")
            addresses = table_rows(nf, 65536, "export addresses", [(self.read, af, 4)])
            for i, (row,) in enumerate(addresses):
                rva, = struct.unpack("<I", row)
                if rva:
                    table[first+i] = self.name(rva) if start <= rva < start+size else rva
            names = table_rows(nn, 65536, "export names", [(self.read, an, 4), (self.read, ao, 2)])
            for address, ordinal in names:
                nr, = struct.unpack("<I", address)
                ix, = struct.unpack("<H", ordinal)
                name = self.name(nr)
                require(ix < nf and first+ix in table and name not in table, "invalid export name or ordinal", symbol=name)
                table[name] = table[first+ix]
        self._exports = table
        return table

    def iter_imports(self):
        start, size = self.dirs[1]
        if not size:
            return
        bound(size, 4*1024*1024, "import directory size")
        slots = set()

        def entries():
            rows = (self.values(start+20*i, "<IIIII") for i in range(size//20))
            def where(i):
                return {"rva": start+20*i, "offset": 20*i}
            for lookup, stamp, forward, dll, iat in frontier(rows, 2048, "import descriptor scan",
                    location=where, missing="import directory missing terminator"):
                if not any((lookup, stamp, forward, dll, iat)):
                    return
                require(dll and iat and not stamp and not forward, "unsupported bound import")
                module = self.name(dll).lower()
                require(module.endswith(".dll") and "/" not in module and "\\" not in module, "import module name")
                base = lookup or iat
                words = (self.values(base+8*j, "<Q")[0] for j in itertools.count())
                for j, value in enumerate(frontier(words, 8192, "import thunks",
                        location=lambda k: {"rva": base+8*k, "offset": 8*k})):
                    if not value:
                        break
                    name = value & 65535 if value>>63 else self.name(value+2)
                    slot = iat+8*j
                    self.read(slot, 8)
                    require(slot not in slots, "duplicate IAT slot", rva=slot)
                    slots.add(slot)
                    yield {"module": module, "symbol": name, "rva": slot}
        yield from frontier(entries(), 8192, "total imports")

    def imports(self, inspect_slot=None):
        admitted = []
        for slot in PE.iter_imports(self):
            if inspect_slot is not None:
                inspect_slot(slot)
            admitted.append(slot)
        return admitted

    def matched_imports(self, planned, check, inspect_slot, *, ordinals=False):
        """Match each declaration to one actual slot, allowing arbitrary order."""
        if not isinstance(planned, list):
            agree_record(planned, [], check)
        actual = iter(self.iter_imports())
        observed = []
        available = Counter()
        matched = Counter()
        for index, pair in enumerate(planned):
            require(isinstance(pair, list) and len(pair) == 2
                    and isinstance(pair[0], str)
                    and (isinstance(pair[1], str) or ordinals and type(pair[1]) is int),
                    "unsupported planned import", field=f"/imports/{index}")
            key = tuple(pair)
            while not available[key]:
                slot = next(actual, None)
                if slot is None:
                    agree([], pair, check, index=index)
                inspect_slot(slot)
                observed.append(slot)
                available[(slot["module"], slot["symbol"])] += 1
            available[key] -= 1
            matched[key] += 1
        # Unmatched observed occurrences and any unseen slot are now surplus.
        for slot in observed:
            key = slot["module"], slot["symbol"]
            if not matched[key]:
                agree(list(key), [], check, rva=slot["rva"])
            matched[key] -= 1
        extra = next(actual, None)
        if extra is not None:
            agree([extra["module"], extra["symbol"]], [], check, rva=extra["rva"])
        return observed

    def iter_relocations(self):
        start, size = self.dirs[5]
        bound(size, 4*1024*1024, "base relocation bytes")
        seen = set()

        def places():
            pos = 0
            while pos < size:
                require(pos+8 <= size, "truncated base relocation", rva=start+pos)
                page, n = self.values(start+pos, "<II")
                require(n >= 8 and n%2 == 0 and pos+n <= size and page%4096 == 0,
                        "base relocation block", rva=start+pos)
                for off in range(pos+8, pos+n, 2):
                    item, = struct.unpack("<H", self.read(start+off, 2))
                    kind, delta = item>>12, item&4095
                    if not kind:
                        continue
                    require(kind == 10, "unsupported base relocation", kind=kind, rva=start+off)
                    place = page+delta
                    require(place not in seen, "duplicate DIR64", rva=place)
                    self.section(place, 8)
                    yield place
                    seen.add(place)
                pos += n
        yield from frontier(places(), MAX_STATES, "base relocations")

    def relocations(self):
        return sorted(PE.iter_relocations(self))


class COFF:
    """Read the original symbol, addend, section and relocation from an AMD64 object."""
    def __init__(self, data):
        machine, count, _, symptr, nsyms, optsize, _ = fields(data, "<HHIIIHH", 0)
        require(machine == 0x8664 and optsize == 0, "AMD64 COFF object")
        st = symptr+18*nsyms
        end_of_strings = None
        def string_end():
            nonlocal end_of_strings
            if end_of_strings is not None:
                return end_of_strings
            strlen, = fields(data, "<I", st)
            require(strlen >= 4, "COFF string table")
            span(data, st, strlen)
            end_of_strings = st+strlen
            return end_of_strings
        def name(b):
            if b[:4] == bytes(4):
                return cstring(data, st+int.from_bytes(b[4:], "little"), string_end())
            if b.startswith(b"/"):
                return cstring(data, st+int(b[1:].rstrip(b"\0")), string_end())
            return b.rstrip(b"\0").decode("ascii")
        self.symbols = {}
        self.sections = {}
        syms = {}
        names = {}
        self.externals = set()
        skip = 0
        symbols = table_rows(nsyms, 65536, "COFF symbols", [(data, symptr, 18)])
        for i, (row,) in enumerate(symbols):
            if skip:
                skip -= 1
                continue
            b, val, sec, typ, storage, aux = struct.unpack("<8sIhHBB", row)
            nm = name(b)
            syms[i] = (nm, sec, val)
            if sec > 0 and storage == 2:
                require(nm not in self.symbols, "duplicate COFF public symbol", symbol=nm)
                self.symbols[nm] = (sec, val)
            if sec == 0 and storage == 2:
                self.externals.add(nm)
            require(i+1+aux <= nsyms, "COFF auxiliary symbol count")
            skip = aux
        string_end()
        sections = table_rows(count, 256, "COFF sections", [(data, 20, 40)])
        for idx, (row,) in enumerate(sections):
            b, _, _, size, raw, rel, _, nr, _, flags = struct.unpack("<8sIIIIIIHHI", row)
            nm = name(b)
            names[idx+1] = nm
            require(nm not in self.sections, "duplicate object section", section=nm)
            rr = []
            for j in range(nr):
                at, sym, kind = fields(data, "<IIH", rel+j*10)
                require(sym in syms and at < size, "COFF relocation location", offset=at)
                rr.append((at, kind, syms[sym]))
            self.sections[nm] = {"index": idx+1, "bytes": span(data, raw, size) if raw else bytes(bound(size, MAX_FILE, "COFF zero-fill")), "relocs": rr, "flags": flags}
        self.names = names
