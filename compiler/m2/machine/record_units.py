"""Counted units of the M1 machine comparison and its outside replay tool.

The provider establishes backing for a unit. The shared iterator checks outer presence
on that same candidate. The caller interprets its values after admission.
"""
from typing import NamedTuple


class Unit(NamedTuple):
    kind: str
    fields: tuple
    budget: str
    backing: str
    error: str
    # Named byte fields in each on-disk component, in physical order.
    layout: tuple = ()


def unit(kind, names, budget, backing, error="incomplete count candidate", layout=()):
    return Unit(kind, tuple(names.split()), str(budget), backing, error, layout)


SECTION = (("name",8),("virtual_size",4),("virtual_address",4),("raw_size",4),("raw_offset",4),
           ("reloc_pointer",4),("line_pointer",4),("reloc_count",2),("line_count",2),("flags",4))
SYMBOL = (("name",8),("value",4),("section_number",2),("symbol_kind",2),("storage_class",1),("aux_count",1))
EXCEPTION = (("begin",4),("end",4),("unwind",4))
DIRECTORY = (("characteristics",4),("timestamp",4),("major_version",2),("minor_version",2),
             ("named_count",2),("id_count",2))
LEAF = (("payload_rva",4),("payload_size",4),("code_page",4),("reserved",4))

UNITS = {
    "PE section count": unit("columns","header",96,"one backed section header",layout=(SECTION,)),
    "COFF sections": unit("columns","header",256,"one backed section header",layout=(SECTION,)),
    "COFF symbols": unit("columns","slot",65536,"one backed ordinary or auxiliary slot",layout=(SYMBOL,)),
    "linked image COFF symbols": unit("columns","slot",200000,"one opaque file-tail slot",layout=(SYMBOL,)),
    "export addresses": unit("columns","address",65536,"one backed RVA",layout=((("address",4),),)),
    "export names": unit("columns","name ordinal",65536,"both parallel array elements",
                         layout=((("name_rva",4),),(("ordinal",2),))),
    "import descriptor scan": unit("tuple","lookup stamp forward dll iat",2048,"five backed 32-bit words"),
    "import thunks": unit("atom","lookup_word",8192,"one backed 64-bit lookup word"),
    "total imports": unit("map","module symbol rva",8192,"distinct validated IAT slot with both lookup and slot backing"),
    "base relocations": unit("atom","place",200000,"one distinct mapped DIR64 place; ABSOLUTE padding supplies no place"),
    "string terminator scan": unit("atom","offset",1025,"one backed byte at this candidate offset"),
    "GNU long member name terminator scan": unit("atom","offset",1023,"a backed two-byte window in a 1024-byte allowance"),
    "archive members": unit("tuple","header_offset name payload",200000,"complete header, trailer, decoded name, declared payload and aligned end"),
    "loaded module count": unit("atom","handle","capacity (256 in production)","one supplied non-null handle"),
    "export forwarding depth": unit("tuple","image module export",16,"one fresh module/symbol lookup with a supplied export"),
    "JSON nodes": unit("tuple","value path",200000,"one node in the parsed document, including JSON null"),
    "fixture dependency paths": unit("atom","path",200000,"one complete decoded Make path token"),
    "build command count": unit("map","stage object argv expanded_argv response_files cwd environment observed_path observed_image observed_file process exit inputs held_input_files outputs",200000,"one fixture command plus the fields required by its stage","incomplete command row"),
    "fixture schedule exploration": unit("atom","state",200000,"one supplied partial schedule"),
    "child stream bytes": unit("atom","byte",8000000,"one received octet"),
    "production commands": unit("map","name argv cwd environment tool held_file exit stdout stderr helper_records","36 (recipe length)","one command plus the fields required by its phase","incomplete production command row"),
    "production held link inputs": unit("map","input file",200000,"one preserved input and file identity","incomplete held link input row"),
    "production range map rows": unit("map","section owner rva size",200000,"one parsed contribution","incomplete production range map row"),
    "production exception records": unit("exception","rva record",200000,"three backed 32-bit runtime-function fields",layout=(EXCEPTION,)),
    "production resource entries": unit("resource","offset is_dir record path parents edge",200000,"root or backed parent edge and a full 16-byte directory or leaf",layout=(DIRECTORY,LEAF)),
    "field dispatcher states": unit("tuple","instruction index",200000,"one new instruction/index pair"),
    "manifest paths": unit("map","path preimage preimage_sha256 postimage_bytes postimage_sha256",128,"one full manifest record","incomplete path record"),
    "patch lines": unit("atom","line",200000,"one complete LF-terminated patch line"),
    "delta paths": unit("tuple","file_heading path_headings hunks",128,"one framed file with its path headings and all declared hunk lines"),
}

for label in ("decoder lines","assembler source lines","map lines","production map literals",
              "compiler search directories","production expanded linker command","compiler include search",
              "recorded include search","production link trace","production header map lines"):
    encoding = "ASCII" if label in ("decoder lines","assembler source lines") else "UTF-8"
    UNITS[label] = unit("atom","line",200000,"one independently decoded "+encoding+" line")

FIELDS = {label: spec.fields for label, spec in UNITS.items()}
PRODUCTION_UNITS = ("program","m1_nat","m1_admission","m1_runtime","m1_records","child","live")
PRODUCTION_PHASES = ("preprocess","macros","compile","assemble")
WRAPPED = {stem+"-"+phase for stem in PRODUCTION_UNITS for phase in PRODUCTION_PHASES}
VARIANTS = {
    "production commands": ("name", {**dict.fromkeys(WRAPPED, ("process",)), "link": ("process",)}),
    "build command count": ("stage", {"link": ("stdout",)}),
}


def required_fields(label, row):
    common = FIELDS[label]
    if label not in VARIANTS or not isinstance(row, dict):
        return common
    selector, choices = VARIANTS[label]
    variant = row.get(selector)
    return common + (choices.get(variant, ()) if isinstance(variant,str) else ())


def missing_key(fields, item):
    if not isinstance(item, dict):
        return "record"
    return next((key for key in fields if key not in item), None)


def incomplete_field(spec, label, item):
    """Return the first absent outer component. Values belong to the consumer."""
    if spec.kind == "map":
        return missing_key(required_fields(label,item), item)
    if spec.kind == "atom":
        return None  # Backing or end-of-input is determined by the source iterator.
    if not isinstance(item,(tuple,list)) or len(item) != len(spec.fields):
        return "record"
    if spec.kind == "columns":
        for key, column, layout in zip(spec.fields,item,spec.layout):
            if not isinstance(column,(bytes, bytearray, memoryview)) or len(column) != sum(width for _,width in layout):
                return key
    elif spec.kind in ("exception","resource"):
        index = spec.fields.index("record")
        layout = spec.layout[1] if spec.kind == "resource" and not item[1] else spec.layout[0]
        width = sum(width for _, width in layout)
        if not isinstance(item[index],(bytes, bytearray, memoryview)) or len(item[index]) != width:
            return "record"
    return None
