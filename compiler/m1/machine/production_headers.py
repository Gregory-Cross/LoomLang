"""Compare mapped on-disk PE header fields against the preserved GNU link map."""

import re

from image import GateError, agree, fields, require, text_lines


MAP_LAYOUT_FIELDS = (
    ("ImageBase", 8, "__image_base__"),
    ("SectionAlignment", 4, "__section_alignment__"),
    ("FileAlignment", 4, "__file_alignment__"),
    ("MajorOperatingSystemVersion", 2, "__major_os_version__"),
    ("MinorOperatingSystemVersion", 2, "__minor_os_version__"),
    ("MajorImageVersion", 2, "__major_image_version__"),
    ("MinorImageVersion", 2, "__minor_image_version__"),
    ("MajorSubsystemVersion", 2, "__major_subsystem_version__"),
    ("MinorSubsystemVersion", 2, "__minor_subsystem_version__"),
)

MAP_LOADER_FIELDS = (
    ("Subsystem", 2, "__subsystem__"),
    ("DllCharacteristics", 2, "__dll_characteristics__"),
    ("SizeOfStackReserve", 8, "__size_of_stack_reserve__"),
    ("SizeOfStackCommit", 8, "__size_of_stack_commit__"),
    ("SizeOfHeapReserve", 8, "__size_of_heap_reserve__"),
    ("SizeOfHeapCommit", 8, "__size_of_heap_commit__"),
    ("LoaderFlags", 4, "__loader_flags__"),
)

MAP_ASSIGNMENT = re.compile(r"\s+0x([0-9a-fA-F]+)\s+(\w+) = 0x([0-9a-fA-F]+)\s*")
MAP_OUTPUT = re.compile(r"(\.\S+)\s+0x([0-9a-fA-F]+)\s+0x([0-9a-fA-F]+)\s*")

DOS_FIELDS = (
    ("e_cblp", 2, "bytes on the last DOS page"),
    ("e_cp", 2, "DOS page count"),
    ("e_crlc", 2, "DOS relocation count"),
    ("e_cparhdr", 2, "DOS header paragraph count"),
    ("e_minalloc", 2, "DOS minimum allocation"),
    ("e_maxalloc", 2, "DOS maximum allocation"),
    ("e_ss", 2, "DOS initial stack segment"),
    ("e_sp", 2, "DOS initial stack pointer"),
    ("e_csum", 2, "DOS checksum"),
    ("e_ip", 2, "DOS initial instruction pointer"),
    ("e_cs", 2, "DOS initial code segment"),
    ("e_lfarlc", 2, "DOS relocation table offset"),
    ("e_ovno", 2, "DOS overlay number"),
    ("e_res", 8, "DOS reserved words"),
    ("e_oemid", 2, "DOS OEM identifier"),
    ("e_oeminfo", 2, "DOS OEM information"),
    ("e_res2", 20, "DOS OEM reserved words"),
)

DIRECTORIES = (
    ("Export", None),
    ("Import", "import records and selected symbols are checked separately"),
    ("Resource", "resource tree and original .rsrc bytes are checked separately"),
    ("Exception", "ordered rows and original .pdata bytes are checked separately"),
    ("Certificate", None),
    ("BaseRelocation", "base-relocation records and original fixups are checked separately"),
    ("Debug", None),
    ("Architecture", None),
    ("GlobalPtr", None),
    ("TLS", None),
    ("LoadConfig", None),
    ("BoundImport", None),
    ("IAT", "original import slots are checked against the declared bounds"),
    ("DelayImport", None),
    ("CLR", None),
    ("Reserved", None),
)


def header_rows(check_constant=None, check_section=None):
    header_symbols = {symbol for _, _, symbol in (*MAP_LAYOUT_FIELDS, *MAP_LOADER_FIELDS)}
    constants, sections = {}, {}
    def admit(line_number, line):
        assignment = MAP_ASSIGNMENT.fullmatch(line)
        if assignment and assignment[2] in header_symbols:
            address, symbol, literal = assignment.groups()
            require(symbol not in constants, "duplicate header map constant",
                    map_symbol=symbol, map_line=line_number)
            value = int(literal, 16)
            agree(int(address, 16), value, "header map literal assignment",
                  map_symbol=symbol, map_line=line_number)
            if check_constant is not None:
                check_constant(symbol, value, line_number)
            constants[symbol] = value, line_number
        output = MAP_OUTPUT.fullmatch(line)
        if output and int(output[3], 16):
            name, address, size = output.groups()
            require(name not in sections, "duplicate mapped output section",
                    map_section=name, map_line=line_number)
            sections[name] = int(address, 16), int(size, 16), line_number
            if check_section is not None:
                check_section(name, *sections[name])
    return admit, (constants, sections)


def _map_headers(data, check_constant=None, check_section=None):
    admit, result = header_rows(check_constant, check_section)
    for line_number, line in enumerate(text_lines(data, "utf-8", 200_000,
                                                  "production header map lines"), 1):
        admit(line_number, line)
    return result


def pe_checksum(data, offset):
    """Fold little-endian 16-bit words, clearing the four checksum bytes."""
    # A word can straddle the checksum field if a PE header is oddly aligned.
    # Clear the bytes before summing so both alignment cases use the same rule.
    total = 0
    for start in range(0, len(data), 2):
        low = 0 if offset <= start < offset+4 else data[start]
        high = data[start+1] if start+1 < len(data) and not offset <= start+1 < offset+4 else 0
        total += low | (high << 8)
        total = (total & 0xffff) + (total >> 16)
    return (total + len(data)) & 0xffffffff


def header_geometry(pe):
    nt, = fields(pe.data, "<I", 60)
    count, = fields(pe.data, "<H", nt+6)
    opt_size, = fields(pe.data, "<H", nt+20)
    opt = nt+24
    directory_count, = fields(pe.data, "<I", opt+108)
    table_end = opt+opt_size+40*count
    require(64 <= nt and directory_count <= len(DIRECTORIES) and
            112+8*directory_count <= opt_size and table_end <= pe.headers,
            "production PE fields outside mapped header", file_offset=nt, rva=nt)
    require(pe.section_alignment > 0 and pe.file_alignment > 0, "zero map alignment")
    return nt, count, opt_size, opt, directory_count, table_end


def compare_header_field(pe, at, width, name, expected, **witness):
    actual = int.from_bytes(pe.data[at:at+width], "little")
    agree(actual, expected, "production PE header field", section="headers", field=name,
          rva=at, file_offset=at, size=width, **witness)


def pe_header_rows(pe):
    nt, count, opt_size, opt, directory_count, table_end = header_geometry(pe)
    def compare_field(at, width, name, expected, **witness):
        compare_header_field(pe, at, width, name, expected, **witness)

    # These fields depend on the profile and complete PE header alone.
    for at, width, name, value in (
            (0,2,"e_magic",0x5a4d),(nt,4,"Signature",0x4550),(nt+4,2,"Machine",0x8664),
            (nt+8,4,"TimeDateStamp",0),(opt,2,"Magic",0x20b),(opt+52,4,"Win32VersionValue",0),
            (opt+60,4,"SizeOfHeaders",((table_end+pe.file_alignment-1)//pe.file_alignment)*pe.file_alignment)):
        compare_field(at,width,name,value)
    for i,(name,basis) in enumerate(DIRECTORIES[:directory_count]):
        if basis is None:
            compare_field(opt+112+8*i,4,name+".VirtualAddress",0)
            compare_field(opt+116+8*i,4,name+".Size",0)

    # These offsets are measured from the PE32+ optional header. Each emitted
    # map witness can be compared as soon as its own line is admitted.
    locations = {}
    for start, group in ((opt+24, MAP_LAYOUT_FIELDS), (opt+68, MAP_LOADER_FIELDS)):
        pos = start
        for name, width, symbol in group:
            locations[symbol] = pos, width, name
            pos += width
    def check_constant(symbol, value, line):
        compare_field(*locations[symbol], value, map_symbol=symbol, map_line=line)

    section_offsets = {pe.data[at:at+8].rstrip(b"\0").decode("ascii"):at
                       for at in range(opt+opt_size, table_end, 40)}
    def check_section(name, address, size, line):
        require(name in section_offsets, "unexpected mapped output section", map_section=name, map_line=line)
        if name == ".text":
            compare_field(opt+4,4,"SizeOfCode",size,map_section=name,map_line=line)
            compare_field(opt+20,4,"BaseOfCode",address-pe.base,map_section=name,map_line=line)
        pos = section_offsets[name]
        witness = dict(pe_section=name, map_section=name, map_line=line)
        if name == ".bss":
            compare_field(pos+8, 4, "VirtualSize", size, **witness)
        compare_field(pos+12, 4, "VirtualAddress", address-pe.base, **witness)
        compare_field(pos+16, 4, "SizeOfRawData", 0 if name==".bss" else size, **witness)

    return header_rows(check_constant, check_section)


def compare_headers(pe, map_data, entry_name, entry_rva, checksum_issues=None, map_witnesses=None):
    """Classify disjoint ranges of file bytes and give their expected mapped RVAs."""
    nt, count, opt_size, opt, directory_count, table_end = header_geometry(pe)

    if map_witnesses is None:
        admit, map_witnesses = pe_header_rows(pe)
        compare_header_field(pe,opt+16,4,"AddressOfEntryPoint",entry_rva,map_symbol=entry_name)
        for number, line in enumerate(text_lines(map_data, "utf-8", 200000, "production header map lines"), 1):
            admit(number, line)
    constants, outputs = map_witnesses

    ledger = []
    offset = 0

    def field(name, width, basis, expected=None, **witness):
        nonlocal offset
        if not width:
            return
        location = dict(section="headers", field=name, rva=offset, file_offset=offset, size=width)
        row = dict(location, basis=basis, **witness)
        if expected is None:
            row["class"] = "trusted"
        else:
            actual = int.from_bytes(pe.data[offset:offset+width], "little")
            agree(actual, expected, "production PE header field", **location, **witness)
            row.update({"class": "compared", "actual": actual, "expected": expected})
        ledger.append(row)
        offset += width

    field("e_magic", 2, "DOS signature", int.from_bytes(b"MZ", "little"))
    for name, width, meaning in DOS_FIELDS:
        field(name, width, f"{meaning}; no retained source for the linker DOS header")
    field("e_lfanew", 4, "PE header location used by the parser; no independent DOS layout")
    field("DOSStub", nt-64, "linker-supplied DOS stub; no retained stub input")

    field("Signature", 4, "PE signature", int.from_bytes(b"PE\0\0", "little"))
    field("Machine", 2, "pinned x86_64-w64-mingw32 target", 0x8664)
    field("NumberOfSections", 2, "nonempty GNU map output sections", len(outputs))
    field("TimeDateStamp", 4, "validated --no-insert-timestamp link argument", 0)
    field("PointerToSymbolTable", 4, "COFF tail location checked by file layout; no independent COFF table reconstruction")
    field("NumberOfSymbols", 4, "COFF tail span checked by file layout; no independent linked COFF symbol count")
    field("SizeOfOptionalHeader", 2, "optional and section table bounds checked; no independent optional-header length")
    field("Characteristics", 2, "GNU map does not specify the complete COFF file flag word")

    field("Magic", 2, "PE32+ format required for the pinned target", 0x20b)
    field("MajorLinkerVersion", 1, "no retained mapping from the linker version to its PE major byte")
    field("MinorLinkerVersion", 1, "no retained mapping from the linker version to its PE minor byte")
    require(".text" in outputs, "missing .text map output section")
    text_address, text_size, text_line = outputs[".text"]
    require("__image_base__" in constants, "missing header map constant", field="ImageBase",
            map_symbol="__image_base__", rva=opt+24, file_offset=opt+24)
    image_base, _ = constants["__image_base__"]
    field("SizeOfCode", 4, "GNU map .text raw extent", text_size, map_section=".text", map_line=text_line)
    field("SizeOfInitializedData", 4, "no independent reconstruction of the GNU linker data-size aggregate")
    field("SizeOfUninitializedData", 4, "no independent reconstruction of the GNU linker zero-fill size aggregate")
    field("AddressOfEntryPoint", 4, "planned startup symbol in GNU map", entry_rva+pe.base-image_base,
          map_symbol=entry_name)
    field("BaseOfCode", 4, "GNU map .text start", text_address-image_base, map_section=".text", map_line=text_line)

    def map_fields(group):
        for name, width, symbol in group:
            require(symbol in constants, "missing header map constant", field=name, map_symbol=symbol,
                    rva=offset, file_offset=offset)
            expected, line = constants[symbol]
            field(name, width, "GNU link map constant", expected, map_symbol=symbol, map_line=line)

    map_fields(MAP_LAYOUT_FIELDS)
    field("Win32VersionValue", 4, "reserved PE32+ field", 0)
    alignment = pe.section_alignment
    file_alignment = pe.file_alignment
    image_size = max(address-image_base + (size+alignment-1)//alignment*alignment
                     for address, size, _ in outputs.values())
    field("SizeOfImage", 4, "end of aligned GNU map output sections", image_size)
    header_size = (table_end+file_alignment-1)//file_alignment*file_alignment
    field("SizeOfHeaders", 4, "header tables rounded to the GNU map file alignment", header_size)
    # A body-byte error has a more specific witness than a whole-file checksum.
    # Preserve that witness when this function is part of the complete comparison.
    checksum_at = offset
    field("CheckSum", 4, "folded PE file checksum including byte length")
    checksum_row = ledger[-1]
    expected_sum = pe_checksum(pe.data, checksum_at)
    stored_sum = int.from_bytes(pe.data[checksum_at:checksum_at+4], "little")
    checksum_row.update({"actual": stored_sum, "expected": expected_sum,
                         "class": "compared" if expected_sum == stored_sum else "uncovered"})

    map_fields(MAP_LOADER_FIELDS)
    field("NumberOfRvaAndSizes", 4, "directory table bounds checked; no independent linker slot count")

    for name, basis in DIRECTORIES[:directory_count]:
        if basis is None:
            field(f"{name}.VirtualAddress", 4, "production profile requires an absent directory", 0)
            field(f"{name}.Size", 4, "production profile requires an absent directory", 0)
        else:
            field(f"{name}.VirtualAddress", 4, f"declared directory start; {basis}")
            field(f"{name}.Size", 4, f"declared directory extent; {basis}")
    field("OptionalHeaderSuffix", opt_size-112-8*directory_count,
          "bytes beyond declared directory table; no retained optional-header extension")

    # PE already checked section-name uniqueness. The nonempty output count plus
    # one map lookup per section checks the complete emitted section inventory.
    for _ in range(count):
        name = pe.data[offset:offset+8].rstrip(b"\0").decode("ascii")
        require(name in outputs, "missing mapped output section", pe_section=name,
                rva=offset, file_offset=offset)
        address, mapped_size, line = outputs[name]
        source = dict(pe_section=name, map_section=name, map_line=line)
        field("Name", 8, "GNU map output name", int.from_bytes(name.encode("ascii"), "little"), **source)
        if name == ".bss":
            field("VirtualSize", 4, "uninitialized GNU map output extent", mapped_size, **source)
        else:
            field("VirtualSize", 4, "GNU map gives the padded output extent; logical contents checked separately", pe_section=name)
        field("VirtualAddress", 4, "GNU map output start", address-image_base, **source)
        field("SizeOfRawData", 4, "GNU map file extent; .bss has no file backing",
              0 if name == ".bss" else mapped_size, **source)
        field("PointerToRawData", 4, "raw file tiling checked; no file offset in GNU map", pe_section=name)
        field("PointerToRelocations", 4, "no independent image COFF relocation pointer", pe_section=name)
        field("PointerToLinenumbers", 4, "no independent image COFF line table pointer", pe_section=name)
        field("NumberOfRelocations", 2, "no independent image COFF relocation count", pe_section=name)
        field("NumberOfLinenumbers", 2, "no independent image COFF line table count", pe_section=name)
        field("Characteristics", 4, "write/execute constraint checked; no complete expected output flags", pe_section=name)
    field("HeaderFileAlignment", pe.headers-table_end, "mapped file alignment after the section table; no retained padding bytes")
    if stored_sum != expected_sum:
        fault = GateError("MISMATCH", "production PE checksum", field="CheckSum", section="headers",
                          rva=checksum_at, file_offset=checksum_at, expected=expected_sum, actual=stored_sum)
        if checksum_issues is None:
            raise fault
        checksum_issues.append(fault.record)
    return ledger
