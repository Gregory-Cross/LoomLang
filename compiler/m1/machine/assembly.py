"""Compare compiler AT&T records with independently decoded Microsoft Intel records."""
import re
from image import text_lines, GateError, agree, bound, require

REG = {"eax": 32, "ecx": 32, "edx": 32, "ebx": 32, "esp": 32, "ebp": 32, "esi": 32, "edi": 32,
       "rax": 64, "rcx": 64, "rdx": 64, "rbx": 64, "rsp": 64, "rbp": 64, "rsi": 64, "rdi": 64}
for _i in range(8, 16):
    REG["r"+str(_i)] = 64
    REG["r"+str(_i)+"d"] = 32

NAME = r"[A-Za-z_][A-Za-z_0-9]*"
OPS = {"mov", "add", "sub", "xor", "cmp", "test", "and", "or", "lea"}
FIRST = re.compile(r"^\s*([0-9A-Fa-f]{16}):\s+((?:[0-9A-Fa-f]{2} )*[0-9A-Fa-f]{2})\s{2,}([A-Za-z][\w.]*)\s*(.*?)\s*$")
MORE = re.compile(r"^\s+([A-Fa-f0-9]{2}(?: [A-Fa-f0-9]{2})*)\s*$")


def first_byte(actual, expected, section, rva, label, range_start):
    if actual == expected:
        return None
    common = min(len(actual), len(expected))
    i = next((n for n in range(common) if actual[n] != expected[n]), common)
    return {"section": section, "range_start_rva": range_start, "rva": rva+i,
            "offset": rva+i-range_start, "origin": label, "location_kind": "byte",
            "expected_byte": expected[i] if i < len(expected) else "EOF",
            "actual_byte": actual[i] if i < len(actual) else "EOF"}


def mismatch_bytes(actual, expected, section, rva, label, range_start=None):
    location = first_byte(actual, expected, section, rva, label, rva if range_start is None else range_start)
    if location:
        raise GateError("MISMATCH", "range byte", expected=location["expected_byte"],
                        actual=location["actual_byte"], **location)


def dump_rows(data, base):
    rows = {}
    last = None
    lines = text_lines(data, "ascii", 200_000, "decoder lines")
    for s in lines:
        m = FIRST.fullmatch(s)
        if m:
            at = int(m[1], 16)-base
            require(at not in rows, "duplicate decoded address", rva=at)
            last = {"rva": at, "bytes": bytes.fromhex(m[2]), "op": m[3].lower(), "args": m[4].lower()}
            rows[at] = last
        elif MORE.fullmatch(s) and last is not None:
            last["bytes"] += bytes.fromhex(s)
        else:
            require(not re.match(r"^\s*[0-9A-Fa-f]{16}:", s), "unparsed Microsoft instruction", line=s)
            last = None
        if last is not None:
            bound(len(last["bytes"]), 15, "AMD64 instruction length")
    require(rows, "empty Microsoft disassembly")
    return rows


def assembly(data, kinds, start_group=None):
    groups = {}
    section = None
    label = None
    active = None
    alignment = 1
    global_names = set()
    lines = text_lines(data, "ascii", 200_000, "assembler source lines")
    for n, s in enumerate(lines, 1):
        s = s.split("#", 1)[0].strip()
        if not s:
            continue
        if s == ".text" or s.startswith(".section "):
            if active is not None:
                active.finish()
                active = None
            section = ".text" if s == ".text" else s.split(None, 1)[1].split(",")[0]
            label = None
            alignment = 1
            continue
        if s.endswith(":"):
            if active is not None:
                active.finish()
            label = s[:-1]
            require(label in kinds and label not in groups, "unbound assembly label", line=n, label=label)
            groups[label] = {"section": section, "records": [], "alignment": alignment}
            if start_group is not None:
                active = start_group(label, groups[label])
            alignment = 1
            continue
        parts = s.split(None, 1)
        op = parts[0]
        args = parts[1] if len(parts) > 1 else ""
        if op == ".globl":
            require(args in kinds, "assembly external symbol coverage", symbol=args, line=n)
            global_names.add(args)
        elif op in {".file", ".def"}:
            pattern = r'"[^"]+"' if op == ".file" else NAME+r";\s*\.scl\s+2;\s*\.type\s+(?:0|32);\s*\.endef"
            require(re.fullmatch(pattern, args), "unsupported assembler metadata", line=n, text=s)
        elif op == ".align":
            require(args in {"1", "2", "4", "8", "16", "32"}, "unsupported source alignment", line=n)
            if active is not None:
                active.finish()
                active = None
            alignment = max(alignment, int(args))
            label = None
        else:
            require(label is not None, "unowned assembly directive/instruction", line=n, text=s)
            groups[label]["records"].append((n, op, args))
            if active is not None:
                active.admit(n, op, args)
    if active is not None:
        active.finish()
    agree(sorted(global_names), sorted(kinds), "assembly external symbol coverage")
    agree(sorted(groups), sorted(kinds), "assembly range coverage")
    return groups


def reg(name, width=None):
    require(name in REG and (width is None or REG[name] == width), "register/width", register=name, width=width)
    return ("reg", name)


def resolve(name, symbols):
    require(name in symbols, "unclassified symbolic target", symbol=name)
    return symbols[name]


def att_operand(arg, width, symbols):
    s = arg.strip()
    if s.startswith("%"):
        return reg(s[1:], width)
    if s.startswith("$"):
        return ("imm", int(s[1:], 0))
    m = re.fullmatch("("+NAME+r")\(%rip\)", s)
    if m:
        return ("rip", resolve(m[1], symbols))
    m = re.fullmatch(r"([+-]?(?:0x[0-9a-f]+|\d+))?\(%(\w+)\)", s)
    if m:
        reg(m[2], 64)
        return ("mem", m[2], int(m[1] or "0", 0))
    raise GateError("INCOMPLETE", "unsupported AT&T operand", operand=s)


def att(op, args, symbols):
    if op == "ret" and not args:
        return ("ret", 64)
    if op == "call":
        return ("call", 64, ("target", resolve(args, symbols)))
    require(op[-1:] in {"l", "q"} and op[:-1] in OPS, "unsupported saved opcode", opcode=op)
    width = {"l": 32, "q": 64}[op[-1]]
    argv = args.split(",")
    require(len(argv) == 2, "binary AT&T arity", opcode=op)
    return (op[:-1], width, att_operand(argv[1], width, symbols), att_operand(argv[0], width, symbols))


def ms_num(s):
    if s.endswith("h"):
        return int(s[:-1], 16)
    require(re.fullmatch(r"-?[0-9]+", s), "Microsoft number", value=s)
    return int(s, 10)


def ms_operand(s, width, base, ins):
    s = s.strip()
    if s in REG:
        return reg(s, width)
    m = re.fullmatch(r"(?:(dword|qword) ptr )?\[([^\]]+)\]", s)
    if m:
        if m[1]:
            agree({"dword": 32, "qword": 64}[m[1]], width, "memory operand width")
        a = m[2]
        if re.fullmatch(r"[0-9a-f]{8,16}h", a):
            # DUMPBIN prints the resolved address. Verify actual RIP addressing mode
            # and the original signed displacement, distinct from absolute addressing.
            raw = ins["bytes"]
            start = 1 if raw and 0x40 <= raw[0] <= 0x4f else 0
            require(len(raw) == start+6 and raw[start+1]&0xc7 == 5, "unsupported symbolic addressing mode")
            rva = ms_num(a)-base
            agree(ins["rva"]+len(raw)+int.from_bytes(raw[-4:], "little", signed=True), rva, "RIP target")
            return ("rip", rva)
        p = re.fullmatch(r"([a-z][a-z0-9]*)([+-].+)?", a)
        require(p, "unsupported Microsoft indirect operand", operand=s)
        reg(p[1], 64)
        return ("mem", p[1], ms_num(p[2]) if p[2] else 0)
    return ("imm", ms_num(s))


def intel(ins, base):
    op, args = ins["op"], ins["args"]
    if op == "ret" and not args:
        return ("ret", 64)
    if op == "call":
        require(re.fullmatch(r"[0-9a-f]{16}", args) and ins["bytes"][:1] == b"\xe8" and len(ins["bytes"]) == 5, "unsupported call binding")
        target = int(args, 16)-base
        agree(ins["rva"]+5+int.from_bytes(ins["bytes"][1:], "little", signed=True), target, "direct call target")
        return ("call", 64, ("target", target))
    require(op in OPS, "unsupported decoded opcode", opcode=op, rva=ins["rva"])
    argv = [x.strip() for x in args.split(",")]
    require(len(argv) == 2, "binary Intel arity", opcode=op)
    widths = [REG[a] for a in argv if a in REG]
    if not widths:
        widths = [32 if a.startswith("dword ptr ") else 64 for a in argv if a.startswith(("dword ptr ", "qword ptr "))]
    require(widths and len(set(widths)) == 1, "ambiguous decoded width", opcode=op)
    w = widths[0]
    return (op, w, ms_operand(argv[0], w, base, ins), ms_operand(argv[1], w, base, ins))


class GroupComparison:
    """Check each source row at the current group address."""
    def __init__(self, pe, rows, symbols, name, kind, group, object_image):
        self.pe, self.rows, self.symbols = pe, rows, symbols
        self.name, self.kind, self.section = name, kind, group["section"]
        self.at = self.start = symbols[name]
        self.object_image = object_image
        self.items = []
        require(self.start%group["alignment"] == 0, "assembly symbol alignment",
                symbol=name, rva=self.start, alignment=group["alignment"])

    def admit(self, line, op, args):
        pe, rows, symbols = self.pe, self.rows, self.symbols
        name, kind, section = self.name, self.kind, self.section
        at, start, items, object_image = self.at, self.start, self.items, self.object_image
        if kind == "code":
            require(at in rows, "unconsumed instruction boundary", symbol=name, section=section,
                    range_start_rva=start, rva=at, offset=at-start)
            ins = rows[at]
            raw = ins["bytes"]
            disk = pe.read(at, len(raw))
            mismatch_bytes(disk, raw, section, at, "Microsoft instruction bytes", start)
            object_rva, object_bytes = object_image
            index = at - object_rva
            require(0 <= index < len(object_bytes), "instruction outside object", section=section, rva=at, symbol=name)
            location = first_byte(disk, object_bytes[index:index+len(raw)], section, at, name, start)
            expected = att(op, args, symbols)
            try:
                actual = intel(ins, pe.base)
            except GateError as err:
                if location:
                    raise GateError("MISMATCH", "instruction bytes", decode=err.record, **location) from err
                err.record.update(section=section, instruction_rva=at, symbol=name, line=line)
                raise
            if actual != expected:
                field = next((i for i, (a, b) in enumerate(zip(actual, expected)) if a != b), min(len(actual), len(expected)))
                details = location or {"location_kind": "decoded-field", "section": section,
                                       "range_start_rva": start, "rva": at, "offset": at-start}
                raise GateError("MISMATCH", "instruction/operand", expected=expected, actual=actual,
                                instruction_rva=at, field=field, line=line, symbol=name, **details)
            if location:
                raise GateError("MISMATCH", "instruction bytes", **location)
            items.append({"line": line, "rva": at, "bytes": raw.hex(), "operation": actual,
                          "source": op+" "+args, "decoded": ins["op"]+" "+ins["args"]})
        else:
            widths = {".byte": 1, ".short": 2, ".long": 4, ".quad": 8}
            require(op in widths, "unsupported assembly data directive", symbol=name, opcode=op)
            w = widths[op]
            if re.fullmatch(NAME, args):
                require(w == 8 and at in pe.relocations(), "missing pointer base relocation", rva=at)
                value = pe.base+resolve(args, symbols)
            else:
                value = int(args, 0)
            raw = (value%(1<<(8*w))).to_bytes(w, "little")
            mismatch_bytes(pe.read(at, w), raw, section, at, name, start)
            items.append({"line": line, "rva": at, "bytes": raw.hex(), "directive": op, "operand": args})
        agree(pe.section(at, len(raw))["name"], section, "range PE section", symbol=name)
        self.at += len(raw)

    def finish(self):
        require(self.items, "empty assembly range", symbol=self.name)
        if self.kind == "code":
            require(self.items[-1]["operation"][0] == "ret", "unclassified final fallthrough", symbol=self.name)
        return self.result()

    def result(self):
        return {"symbol":self.name, "kind":self.kind, "section":self.section,
                "rva":self.start, "end":self.at, "items":self.items}

def compare_group(pe, rows, symbols, name, kind, group, object_image=None):
    comparison = GroupComparison(pe, rows, symbols, name, kind, group, object_image)
    for line, op, args in group["records"]:
        comparison.admit(line, op, args)
    return comparison.finish()
