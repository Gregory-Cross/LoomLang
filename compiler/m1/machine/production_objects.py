"""Resolve named GNU linker inputs and their COFF members from preserved bytes."""
import re
from pathlib import Path

from image import COFF, agree, agree_selection, checked_file, digest, require, terminator, text_lines
from linkdata import archive_rows

ROW = re.compile(r"\s+(\.\S+|\*fill\*|COMMON)\s+0x([\da-fA-F]+)\s+0x([\da-fA-F]+)(?:\s+(.*?))?\s*")
SYMBOL = re.compile(r"\s+0x([\da-fA-F]+)\s+([.$A-Za-z_][\w.$]*)\s*")
ARCHIVE = re.compile(r"(.+\.a)\(([^()/\\]+)\)")


def parse_map(data, base, after_line=None, on_load=None, on_symbol=None):
    parts, fills, loads, symbols = [], [], [], {}
    pending_aliases = {}
    declarations = {}

    def declare(name, rva, row, column, check):
        first_row, first_column = declarations.setdefault(name, (row, column))
        agree(rva, symbols.setdefault(name, rva), check, symbol=name, line=row,
              column=column, previous_line=first_row, previous_column=first_column)

        for alias, expected, line in pending_aliases.pop(name, ()):
            agree(expected, rva, "linker alias address", symbol=alias, line=line, previous_line=first_row)

        if on_symbol is not None:
            on_symbol(name,rva)

    pending = None
    for row_number, line in enumerate(text_lines(data,"utf-8",200_000,"map lines"), 1):
        if pending and re.match(r"^\s+0x[\da-fA-F]+\s+0x",line):
            line = pending+" "+line.strip()
        pending = line if re.fullmatch(r" \.\S+",line) else None
        if line.startswith("LOAD "):
            path = line[5:].strip()
            if on_load is not None:
                on_load(path, row_number)
            loads.append(path)
        part = None
        row = ROW.fullmatch(line)
        if row and (int(row[3],16) or row[1] in (".idata$4",".idata$5")):
            part = dict(section=row[1],rva=int(row[2],16)-base,size=int(row[3],16),owner=(row[4] or "").strip())
            (fills if row[1]=="*fill*" else parts).append(part)
        assign = re.fullmatch(r"\s+0x([\da-fA-F]+)\s+([.$A-Za-z_][\w.$]*) = (\.|0x[\da-fA-F]+|[.$A-Za-z_][\w.$]*)\s*",line)
        if assign and assign[2]!=".":
            at=int(assign[1],16)-base
            declare(assign[2], at, row_number, assign.start(2)+1, "conflicting linker assignment")
            name, rhs = assign[2], assign[3]
            if rhs.startswith("0x"):
                agree(at, int(rhs,16)-base, "linker absolute assignment", symbol=name, line=row_number)
            elif rhs in symbols:
                agree(at, symbols[rhs], "linker alias address", symbol=name, line=row_number,
                      previous_line=declarations[rhs][0])
            elif rhs != ".":
                pending_aliases.setdefault(rhs, []).append((name, at, row_number))
        symbol = SYMBOL.fullmatch(line)
        if symbol:
            rva=int(symbol[1],16)-base
            declare(symbol[2], rva, row_number, symbol.start(2)+1, "conflicting map symbol")
        if after_line is not None:
            after_line(row_number, part)
    return parts,symbols,loads,fills


ARCHIVE_TRACE = re.compile(r"\((.+\.a)\)([^/\\()]+)")


def trace_files(report, members):
    cwd = Path(report["cwd"])
    for line in text_lines(checked_file(report["commands"][-1]["stdout"]),"utf-8",200_000,"production link trace"):
        if line.endswith((".a",".o")):
            member = ARCHIVE_TRACE.fullmatch(line)
            if member:
                members.add(((cwd/member[1]).resolve(),member[2]))
            else:
                yield (cwd/line).resolve()


def object_sources(report, held, parts, loads, trace_members=None):
    cwd = Path(report["cwd"])
    expected = {Path(x).resolve() for x in report["link_preservation"]["actual_files"]}
    count = 0
    observed = set()
    trace = None
    if trace_members is None:
        trace_members = set()
        trace = trace_files(report, trace_members)
    for name in loads:
        if name == "dll stuff":
            continue
        path = (cwd/name).resolve()
        if path not in expected:
            agree_selection(str(path), None, "link map file selection", index=count)
        if trace is not None:
            actual = next(trace, None)
            agree_selection(str(actual) if actual is not None else None, str(path), "link trace file order", index=count)
        observed.add(path)
        count += 1
    if trace is not None:
        extra = next(trace, None)
        if extra is not None:
            agree_selection(str(extra), None, "link trace file order", index=count)
    agree(sorted(map(str,observed)),sorted(map(str,expected)),"link map file selection")
    objects, archives, bindings = {}, {}, {}
    seen = set()
    for part in parts:
        if part["rva"] < 0 or part["owner"] in seen:
            continue
        owner = part["owner"]
        seen.add(owner)
        member=ARCHIVE.fullmatch(owner)
        if member:
            path=(cwd/member[1]).resolve()
            require((path,member[2]) in trace_members and path in expected,"selected archive member",owner=owner)
            archives.setdefault(path,{})[member[2]]=owner
        elif owner.endswith(".o"):
            path=(cwd/owner).resolve()
            require(path in expected,"selected link object",owner=owner)
            raw=checked_file(held[path]);objects[owner]=COFF(raw);bindings[owner]=held[path]
    for path,wanted in archives.items():
        data=checked_file(held[path])
        require(data[:8]==b"!<arch>\n","GNU archive signature",path=str(path))
        longs=b""
        for off,key,raw in archive_rows(data):
            if key=="//":
                longs=raw
                continue
            if key in ("/","/SYM64/"):
                continue
            if key.startswith("/"):
                index=int(key[1:])
                end=terminator(longs,index,len(longs),b"/\n",1024,"GNU long member name", ascii_payload=True)
                key=longs[index:end].decode("ascii")
            else:
                key=key.rstrip("/")
            if key in wanted:
                owner=wanted[key]
                require(owner not in objects,"ambiguous archive member",owner=owner)
                objects[owner]=COFF(raw)
                bindings[owner]={"archive":held[path],"member":key,"offset":off+60,"bytes":len(raw),"sha256":digest(raw)}
        require(all(owner in objects for owner in wanted.values()),"missing archive member",path=str(path))
    return objects,bindings
