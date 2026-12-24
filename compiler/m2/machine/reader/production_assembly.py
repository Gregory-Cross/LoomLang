"""Compare the regular compiler's labelled GNU assembly with the final disassembly."""
import ast
import re
from typing import NamedTuple
from assembly import mismatch_bytes
from image import agree, require, text_lines

LABEL = re.compile(r"^[.$A-Za-z_][\w.$]*$")
SCALAR = {".quad":8,".long":4,".word":2,".byte":1}
SEH = {".seh_pushreg", ".seh_stackalloc", ".seh_setframe", ".seh_endprologue"}


# M2, erratum 19. Check names before direct-call resolution. Never rewrite
# the line passed to the strict grammar, even for a comment or a string.
_PROBE = "___chkstk_ms"
_PROBE_CHECK = "unadmitted stack probe reference"
_TOKEN = re.compile(r'/\*|#|[;:]|"(?:[^"\\]|\\.)*"|[\w.$]+')
_STRING_DIRECTIVES = {".ascii", ".asciz", ".string", ".file", ".ident"}


def _assembly_lines(data):
    scan = _PROBE.encode("ascii") in data
    block = False
    for line, text in enumerate(text_lines(data, "ascii", 200_000, "assembler source lines"), 1):
        hit = False
        if scan:
            pos, opcode = 0, None
            while pos < len(text):
                if block:
                    end = text.find("*/", pos)
                    if end < 0:
                        break
                    pos, block = end + 2, False
                    continue
                match = _TOKEN.search(text, pos)
                if match is None:
                    break
                word, pos = match[0], match.end()
                if word == "#":
                    break
                if word == "/*":
                    block = True
                elif word in (";", ":"):
                    opcode = None
                elif (word == _PROBE
                      or (word == "$" + _PROBE and opcode is not None and not opcode.startswith("."))
                      or (word == '"' + _PROBE + '"' and opcode not in _STRING_DIRECTIVES)):
                    # An instruction can use a dollar-prefixed immediate.
                    # The same prefix on a label or scalar is part of its name.
                    hit = True
                    break
                elif opcode is None:
                    opcode = word
        yield line, text, hit


def _probe_only(data, owner):
    # No location counter is available after a missing or failed dependency.
    for line, _, hit in _assembly_lines(data):
        require(not hit, _PROBE_CHECK, unit=owner, line=line)


def mapped_literal(pe, origin, at, size):
    """Slice PE.mapped_section without materializing the whole virtual section."""
    sec = pe.section(at, size)
    require(sec["rva"] <= origin <= at, "literal outside contribution section", rva=at, size=size)
    count = min(size, max(0, sec["raw_size"] - (at - sec["rva"])))
    prefix = pe.read(at, count) if count else b""
    return prefix + bytes(size - count)


def collect(data, coff, parts, rows, pe, owner, linked_text, link_symbols=None, exception_rows=None):
    """Associate labels with byte positions using section cursors and decoder boundaries."""
    cursor = {name:part["rva"] for name,part in parts.items()}
    labels, code, literals, functions, unwind = {}, [], [], {}, []
    section = ".text"
    active = None
    prologue = None
    declared=set()
    available = {}
    pending = {}
    def defer(name, action):
        pending.setdefault(name, []).append(action)

    def bind(name, va):
        available[name] = va
        for action in pending.pop(name, ()):
            action()

    def check_line(at, number, op, arg, ins, function):
        expected, actual = instruction(op, arg, ins, available, defer_symbols=True)
        where = dict(unit=owner, line=number, section=".text", rva=at, origin=function,
                     offset=at-functions[function][0])
        # A forward label can change only its address component. Compare every
        # other operand and the operation now, then finish at the declaration.
        unresolved = {}
        partial = list(expected)
        for i, value in enumerate(expected):
            if isinstance(value,tuple) and isinstance(value[-1], SymbolOffset):
                ref = value[-1]
                unresolved[ref.name] = None
                if i < len(actual) and isinstance(actual[i],tuple):
                    partial[i] = (*value[:-1], actual[i][-1])
        agree(actual, partial, "production decoded operation and operands", **where)
        if unresolved:
            def resolved():
                if all(name in available for name in unresolved):
                    expected, actual = instruction(op,arg,ins,available)
                    agree(actual, expected, "production decoded operation and operands", **where)
            for name in unresolved:
                defer(name, resolved)

    def check_literal(at, section, value, number):
        if isinstance(value,tuple):
            width,expr=value
            try:
                address_value=int(expr,0)
            except ValueError:
                address_value=address(expr,available,True)
                if isinstance(address_value,SymbolOffset):
                    defer(address_value.name, lambda:check_literal(at,section,value,number))
                    return
            require(-(1<<(8*width-1))<=address_value<(1<<(8*width)), "out of range assembly literal",line=number)
            value=(address_value%(1<<(8*width))).to_bytes(width,"little")
        if value:
            mismatch_bytes(mapped_literal(pe,parts[section]["rva"],at,len(value)),value,section,at,"assembly line "+str(number),parts[section]["rva"])

    for line, text, hit in _assembly_lines(data):
        require(not hit, _PROBE_CHECK, unit=owner, line=line, rva=cursor.get(section))
        text=text.strip()
        if not text:
            continue
        words=text.split(None,1)
        op=words[0];arg=words[1] if len(words)==2 else ""
        if text in (".text",".data",".bss"):
            section = text
            continue
        if op==".section":
            section = checked_section(arg,coff,parts,line)
            continue
        if text.endswith(":"):
            name=text[:-1]
            require(section in cursor and LABEL.fullmatch(name) and name not in labels,"production assembly label",unit=owner,line=line,label=name)
            labels[name]=cursor[section]
            if name in coff.symbols:
                idx, off = coff.symbols[name]
                agree(labels[name],parts[coff.names[idx]]["rva"]+off,"COFF and assembly symbol",symbol=name,unit=owner)
            if exception_rows is not None and name in functions:
                require(labels[name]==functions[name][0], "assembly unwind entry label", symbol=name)
            bind(name, pe.base+labels[name])
            continue
        if op==".file":
            require(re.fullmatch(r'"[^"\\]+"',arg),"unsupported assembly file directive",line=line)
            continue
        if op==".def":
            require(re.fullmatch(r"[\w.$]+;\s*\.scl\s+[23];\s*\.type\s+(?:0|32);\s*\.endef",arg),
                    "unsupported assembly symbol declaration",line=line)
            continue
        if op==".globl":
            require(LABEL.fullmatch(arg) and arg not in declared,"invalid assembly public symbol",line=line)
            require(arg in coff.symbols,"assembly and COFF public definitions",unit=owner,symbol=arg)
            declared.add(arg);continue
        if op==".ident":
            require(re.fullmatch(r'"[^"\\]*"',arg) and ".rdata$zzz" in parts,"assembly compiler identification",line=line)
            ident=arg[1:-1].encode("ascii")+b"\0";part=parts[".rdata$zzz"]
            require(len(ident)<=part["size"] and cursor[".rdata$zzz"]==part["rva"],"compiler identification extent",line=line)
            literals.append((part["rva"],".rdata$zzz",ident.ljust(part["size"],b"\0"),line))
            check_literal(*literals[-1])
            cursor[".rdata$zzz"]+=part["size"]
            continue
        at=cursor.get(section)
        require(at is not None,"missing assembly contribution",section=section,unit=owner,line=line)
        if op==".seh_proc":
            require(active is None and LABEL.fullmatch(arg) and arg not in functions,"unwind procedure start",unit=owner,line=line)
            active=arg;functions[arg]=[at,None]
            if exception_rows is not None:
                require(at in exception_rows,"assembly and exception function extent",origin=arg,rva=at)
                if arg in labels:
                    require(labels[arg]==at, "assembly unwind entry label", symbol=arg)
            ref = unwind_reference(pe,arg,exception_rows[at][1]) if exception_rows is not None else None
            prologue = UnwindComparison(arg,ref)
        elif op==".seh_endproc":
            require(active is not None,"unwind procedure end",unit=owner,line=line)
            prologue.finish()
            functions[active][1]=at
            if exception_rows is not None:
                start = functions[active][0]
                if active in labels:
                    require(labels[active]==start, "assembly unwind entry label", symbol=active)
                require(start in exception_rows and exception_rows[start][0]==at,
                        "assembly and exception function extent", origin=active, rva=start)
            active=None
        elif op in SEH:
            require(active is not None,"unowned unwind directive",unit=owner,line=line)
            prologue.admit(at-functions[active][0],op,arg)
            unwind.append((active,at,op,arg))
        elif op==".align":
            align=int(arg);require(align in (1,2,4,8,16,32),"assembly alignment",line=line)
            size=(-at)%align
            if size:
                require(section!=".text","unmodelled text alignment",line=line)
                literals.append((at,section,bytes(size),line))
                check_literal(*literals[-1])
                cursor[section]+=size
        elif op==".space" or op==".ascii" or op in SCALAR:
            if op==".ascii":
                require(re.fullmatch(r'"(?:[^"\\]|\\.)*"',arg) is not None,"production string directive",line=line)
                value=ast.literal_eval("b"+arg);size=len(value)
            elif op==".space":
                size=int(arg);require(0<=size<=parts[section]["size"],"assembly space",line=line)
                value=bytes(size)
            else:
                size=SCALAR[op];value=(size,arg)
            literals.append((at,section,value,line));check_literal(at,section,value,line);cursor[section]+=size
        else:
            require(not op.startswith(".") and section==".text" and active is not None,
                    "unsupported production assembly record",line=line,text=text,unit=owner)
            require(at in rows,"undecoded production instruction",rva=at,line=line,unit=owner)
            ins=rows[at]
            offset = at - parts[section]["rva"]
            actual = pe.read(at, len(ins["bytes"]))
            reference = linked_text[offset:offset+len(actual)]
            mismatch_bytes(actual, reference, section, at, active, functions[active][0])
            mismatch_bytes(actual, ins["bytes"], section, at, active, functions[active][0])
            check_line(at,line,op,arg,ins,active)
            code.append((at,line,op,arg,ins,active));cursor[section]+=len(ins["bytes"])
        require(cursor[section]<=parts[section]["rva"]+parts[section]["size"],
                "production source exceeds contribution",unit=owner,section=section,line=line)
    require(active is None,"unclosed unwind procedure",unit=owner)
    agree(sorted(declared),sorted(coff.symbols),"assembly and COFF public definitions",unit=owner)
    if link_symbols is not None:
        for name in list(pending):
            require(name in link_symbols, "unresolved assembly expression", expression=name)
            bind(name, pe.base+link_symbols[name])
    return labels,code,literals,functions,unwind,cursor

# The two syntax readers produce the same operand tuples. Addresses use VAs.
_WIDTH = {"byte":8,"word":16,"dword":32,"qword":64,"mmword":64,"xmmword":128}
_SUFFIX = {"b":8,"w":16,"l":32,"q":64}
_ALIASES = {"cltq":"cdqe","movzbl":"movzx","movsbl":"movsx","movabsq":"mov","movslq":"movsxd","divq":"div"}
_BASE_OPS = {"mov","lea","cmp","test","add","sub","and","or","xor","imul","mul","not","push","pop","shr","sal","shl"}
_PLAIN = {"ret","nop","call","jmp","pxor","movups"}
_REGISTER = re.compile(r"(?:[re](?:ax|bx|cx|dx|si|di|bp|sp)|[abcd][lh]|[sd]il|[bs]pl|[abcd]x|r(?:[89]|1[0-5])(?:d|w|b)?|xmm[0-9]+)")
_MASK = (1<<64)-1


class SymbolOffset(NamedTuple):
    name: str
    offset: int

def address(expr, symbols, defer_symbols=False):
    prefix = re.fullmatch(r"([+-]?\d+)\+([.$A-Za-z_][\w.$]*)",expr)
    suffix = re.fullmatch(r"([.$A-Za-z_][\w.$]*)([+-]\d+)?",expr)
    require(prefix or suffix, "unresolved assembly expression", expression=expr)
    name, offset = (prefix[2],int(prefix[1])) if prefix else (suffix[1],int(suffix[2] or 0))
    if defer_symbols and name not in symbols:
        return SymbolOffset(name,offset)
    require(name in symbols, "unresolved assembly expression", expression=expr)
    return symbols[name]+offset


def src_operand(text, width, symbols, defer_symbols=False):
    text=text.strip().removeprefix("*")
    if text.startswith("%") and _REGISTER.fullmatch(text[1:]):
        return ("reg",text[1:])
    if text.startswith("$"):
        return ("imm",int(text[1:],0) % (1<<width))
    m=re.fullmatch(r"([^()]*)\(([^()]*)\)",text)
    if m:
        disp=m[1] or "0";regs=m[2].replace("%","").split(",")
        if regs==["rip"]:
            return ("mem",width,(),address(disp,symbols,defer_symbols))
        terms={}
        if regs[0]:terms[regs[0]]=1
        if len(regs)>1 and regs[1]:terms[regs[1]]=terms.get(regs[1],0)+int(regs[2] if len(regs)>2 else 1)
        return ("mem",width,tuple(sorted(terms.items())),int(disp,0)&_MASK)
    return ("target",address(text,symbols,defer_symbols))


def ms_number(text):
    return int(text[:-1],16) if text.endswith("h") else int(text,10)


def decoded_operand(text,width,branch):
    text=text.strip()
    if _REGISTER.fullmatch(text):
        return ("reg",text)
    m=re.fullmatch(r"(?:(\w+) ptr )?\[([^\[\]]+)\]",text)
    if m:
        require(m[1] is None or m[1] in _WIDTH,"unknown decoded memory width",operand=text)
        size=_WIDTH.get(m[1],0)
        terms={};offset=0
        for token in re.findall(r"[+-]?[^+-]+",m[2]):
            token=token.removeprefix("+")
            k=re.fullmatch(r"([a-z][a-z0-9]*)(?:\*(\d+))?",token)
            if k and _REGISTER.fullmatch(k[1]):
                terms[k[1]]=terms.get(k[1],0)+int(k[2] or 1)
            else:
                offset+=ms_number(token)
        return ("mem",size,tuple(sorted(terms.items())),offset&_MASK)
    if branch:
        return ("target",int(text,16))
    return ("imm",ms_number(text) % (1<<width))


def register_width(k):
    if k.startswith("xmm"):return 128
    if k.startswith("e") or re.fullmatch(r"r\d+d",k):return 32
    if k.startswith("r") and k[-1] not in "bw":return 64
    if k.endswith(("w","x")):return 16
    return 8


# M2. Match the complete declaration and its own COFF contribution.
def checked_section(arg, coff, parts, line):
    expected = {'.bss,"w"': (".bss",0xc0000080), '.rdata,"dr"': (".rdata",0x40000040)}
    require(arg in expected, "unsupported production section flags", line=line, declaration=arg)
    name, flags = expected[arg]
    require(name in parts and name in coff.sections, "missing assembly contribution", section=name, line=line)
    # COFF bits 20..23 encode the object's alignment, not GNU content or access flags.
    agree(coff.sections[name]["flags"] & ~0x00f00000, flags,
          "assembly and COFF section characteristics", section=name, line=line)
    return name


# Rows in x86 condition-number order. The first spelling names the predicate.
_CONDITIONS = ("o", "no", "b c nae", "ae nb nc", "e z", "ne nz", "be na", "a nbe",
               "s", "ns", "p pe", "np po", "l nge", "ge nl", "le ng", "g nle")
_CONDITIONAL = {prefix+alias: (prefix,prefix+row.split()[0])
                for prefix in ("j","set","cmov") for row in _CONDITIONS for alias in row.split()}
_SSE_MOVES = {"movdqa","movdqu"}
_WORD_REGS = {"si","di","bp","sp"}
_ADDR_REG = r"%r(?:ax|bx|cx|dx|si|di|bp|sp|[89]|1[0-5])"
_MEMORY = re.compile(rf"[-+]?(?:[0-9]+|0x[0-9a-fA-F]+)\(({_ADDR_REG})?(?:,({_ADDR_REG})(?:,[1248])?)?\)")


def data_operand(text, width, symbols, defer_symbols):
    if text.startswith("%"):
        reg = text[1:]
        if width == 128:
            require(re.fullmatch(r"xmm(?:[0-9]|1[0-5])",reg), "expected XMM register")
        elif reg in _WORD_REGS:
            require(width == 16, "source register width")
        else:
            require(_REGISTER.fullmatch(reg) and register_width(reg)==width, "source register width", register=reg)
        return ("reg",reg)
    if not text.endswith("(%rip)"):
        form = _MEMORY.fullmatch("0"+text if text.startswith("(") else text)
        require(form and any(form.groups()) and form[2]!="%rsp", "unsupported data address", operand=text)
    require(not text.startswith("*"), "indirect data notation")
    value = src_operand(text,width,symbols,defer_symbols)
    require(value[0]=="mem", "expected data memory operand")
    return value


def family_instruction(op, arg, ins, symbols, defer_symbols):
    family, name = _CONDITIONAL.get(op,("sse",op))
    args = [a.strip() for a in re.split(r",\s*(?![^()]*\))",arg)]
    require(len(args)==(1 if family in ("j","set") else 2) and all(args), "family operand count", opcode=op)
    width = 64
    if family=="j":
        expect = [("target",address(args[0],symbols,defer_symbols))]
    else:
        width = 8 if family=="set" else 128
        if family=="cmov":
            dest = args[1]
            require(dest.startswith("%"), "conditional move register destination")
            width = 16 if dest[1:] in _WORD_REGS else register_width(dest[1:])
            require(width in (16,32,64), "conditional move width")
        expect = [data_operand(t,width,symbols,defer_symbols) for t in args]
        if family=="sse":
            require(any(t[0]=="reg" for t in expect), "SSE move requires a register")
    actual = []
    for a in ins["args"].split(","):
        a = a.strip()
        if family=="j":
            require(re.fullmatch(r"[0-9a-f]+",a), "decoded direct target")
        actual.append(("reg",a) if a in _WORD_REGS else decoded_operand(a,width,family=="j"))
    decoded = _CONDITIONAL.get(ins["op"],(None,ins["op"]))[1]
    return [name,*reversed(expect)],[decoded,*actual]


def instruction(op,arg,ins,symbols,defer_symbols=False):
    if op in _CONDITIONAL or op in _SSE_MOVES:
        return family_instruction(op,arg,ins,symbols,defer_symbols)
    width = _SUFFIX.get(op[-1],64)
    if op in _ALIASES:
        name=_ALIASES[op]
    elif op in _PLAIN:
        name=op
    else:
        require(op[-1] in _SUFFIX and op[:-1] in _BASE_OPS,"unsupported production opcode",opcode=op)
        name=op[:-1]
    if name=="sal":name="shl"
    if op=="movq" and "xmm" in arg:name="movq"
    args = re.split(r",\s*(?![^()]*\))",arg) if arg else []
    widths=[width]*len(args)
    if op in ("movzbl","movsbl"):widths=[8,32]
    # M2, A-1a F1. Named rule: AT&T movslq is decoded movsxd, sign-extending a
    # 32-bit register or memory source into a 64-bit register. cltq stays cdqe.
    if op=="movslq":widths=[32,64]
    if name=="lea" and widths:widths[0]=0
    if name=="movups":widths=[128]*len(args)
    expect=[src_operand(t,w,symbols,defer_symbols) for t,w in zip(args,widths)]
    for operand,w in zip(expect,widths):
        if operand[0]=="reg" and op not in ("pxor","movq") and name not in ("call","jmp","shl","shr"):
            require(register_width(operand[1])==w,"source register width",opcode=op,register=operand[1])
    if name in ("shl","shr") and len(expect)==1:
        expect.insert(0,("imm",1))
    # M2, E4. Named rule: AT&T divq is decoded div with rax written out, as mul is. No other width of div is admitted.
    if name in ("mul","div"):expect.append(("reg","rax"))
    if op=="movq":
        for operand in expect:
            if operand[0]=="reg":require(register_width(operand[1]) in (64,128),"source move width")
    branch=name.startswith("j") or name=="call"
    if branch and args:
        indirect=bool(args[0].startswith("*"))
        require((expect[0][0]!="target")==indirect,"unsupported indirect branch notation",opcode=op,operand=args[0])
    actual=[decoded_operand(a,width,branch) for a in ins["args"].split(",")] if ins["args"] else []
    return [name,*reversed(expect)],[ins["op"],*actual]


def compare_source(pe, owner, collected, parts, syms, exception_rows):
    labels,code,literals,functions,unwind,cursor=collected
    symbols={name:pe.base+rva for name,rva in {**syms,**labels}.items()}
    for at,line,op,arg,ins,func in code:
        expected,actual=instruction(op,arg,ins,symbols)
        agree(actual,expected,"production decoded operation and operands",unit=owner,line=line,
              section=".text",rva=at,origin=func,offset=at-functions[func][0])
    for at,section,value,line in literals:
        if isinstance(value,tuple):
            width,expr=value
            try:number=int(expr,0)
            except ValueError:number=address(expr,symbols)
            require(-(1<<(8*width-1))<=number<(1<<(8*width)),"out of range assembly literal",line=line)
            value=(number% (1<<(8*width))).to_bytes(width,"little")
        if value:mismatch_bytes(mapped_literal(pe,parts[section]["rva"],at,len(value)),value,section,at,"assembly line "+str(line),parts[section]["rva"])
    for name,(start,end) in functions.items():
        require(name in labels and labels[name]==start,"assembly unwind entry label",symbol=name)
        require(start in exception_rows and exception_rows[start][0]==end,"assembly and exception function extent",origin=name,rva=start)
    # M2, A-1a F3. A named label does not begin with ".L". check_image.py
    # compares this inventory, with RVAs, against the plan's symbol keys.
    named={name:rva for name,rva in labels.items() if not name.startswith(".L")}
    # M2, B4a. Full frame bytes of each function: the return address, the saved
    # registers and the fixed allocation. These sums only repeat the directives.
    # The proof is the comparison of the same directives with the image's own
    # unwind table: in collect when it has the exception rows, as in every
    # strict check, and in check_unwind.
    frames=dict.fromkeys(functions,8)
    for name,_,op,arg in unwind:
        if op==".seh_pushreg":frames[name]+=8
        elif op==".seh_stackalloc":frames[name]+=int(arg)
    return {"functions":functions,"frames":frames,"labels":len(labels),"named_labels":named,"instructions":len(code),
            "literal_records":len(literals),"unwind_directives":len(unwind)}

UNWIND_REGISTERS = ["rax","rcx","rdx","rbx","rsp","rbp","rsi","rdi",*(f"r{i}" for i in range(8,16))]


def unwind_reference(pe, fn, u):
    flagver,prolog,count,frame=pe.values(u,"<BBBB")
    agree(flagver,1,"owned unwind version and flags",origin=fn,rva=u)
    actual=[];i=0
    while i<count:
        at,code=pe.values(u+4+2*i,"<BB");op=code%16;info=code//16;i+=1
        if op==0:
            item=("push","%"+UNWIND_REGISTERS[info])
        elif op==3 and info==0:
            item=("frame",None)
        elif op==2:
            item=("alloc",8*(info+1))
        elif op==1 and info in (0,1):
            extra=1+info
            require(i+extra<=count,"truncated unwind allocation",origin=fn,rva=u+4+2*i)
            amount,=pe.values(u+4+2*i,"<H" if info==0 else "<I");i+=extra
            item=("alloc",amount*8 if info==0 else amount)
        else:
            require(False,"unmodelled owned unwind operation",origin=fn,rva=u+4+2*(i-1))
        actual.append((at,*item))
    return u,prolog,frame,list(reversed(actual))


class UnwindComparison:
    def __init__(self, fn, reference=None):
        self.fn = fn
        self.reference = reference
        self.prologue = None
        self.frame = 0
        self.actions = []

    def admit(self, offset, op, arg):
        if op == ".seh_endprologue":
            require(self.prologue is None, "duplicate end of prologue", origin=self.fn)
            self.prologue = offset
            if self.reference is not None:
                u, prologue, frame, expected = self.reference
                agree(prologue, offset, "owned unwind prologue length", origin=self.fn, rva=u)
                agree(frame, self.frame, "owned unwind frame register and offset", origin=self.fn, rva=u)
                agree(expected,self.actions,"owned assembly and encoded unwind operations",origin=self.fn,rva=u)
            return
        require(self.prologue is None, "unwind directive after prologue", origin=self.fn)
        if op == ".seh_pushreg":
            item = (offset,"push",arg)
        elif op == ".seh_setframe":
            reg, amount = (x.strip() for x in arg.split(","))
            size = int(amount)
            require(size%16==0 and 0<=size<=240, "unwind frame offset", origin=self.fn)
            self.frame = UNWIND_REGISTERS.index(reg.lstrip("%")) + size//16*16
            item = (offset,"frame",None)
        else:
            item = (offset,"alloc",int(arg))
        index = len(self.actions)
        self.actions.append(item)
        if self.reference is not None:
            u, _, _, expected = self.reference
            agree(expected[index:index+1],[item],"owned assembly and encoded unwind operations",origin=self.fn,rva=u,index=index)

    def finish(self):
        if self.reference is not None:
            u,prologue,frame,expected = self.reference
            agree(prologue,self.prologue,"owned unwind prologue length",origin=self.fn,rva=u)
            agree(frame,self.frame,"owned unwind frame register and offset",origin=self.fn,rva=u)
            agree(expected,self.actions,"owned assembly and encoded unwind operations",origin=self.fn,rva=u)


def check_unwind(pe, functions, directives, exception_rows):
    comparisons = {}
    for fn, (start, _) in functions.items():
        comparisons[fn] = UnwindComparison(fn,unwind_reference(pe,fn,exception_rows[start][1]))
    for fn, at, op, arg in directives:
        comparisons[fn].admit(at-functions[fn][0],op,arg)
    for comparison in comparisons.values():
        comparison.finish()


def control_edges(code, labels, syms, rows, functions, imports, pe, base_fixups, thunks, private):
    from production_callbacks import field_dispatch
    lookup={**syms,**labels}
    slots={s["rva"]:s["symbol"] for s in imports}
    evidence=[];prior=None
    for at,line,op,args,ins,func in code:
        next_rva=at+len(ins["bytes"])
        if op not in ("ret","jmp"):
            require(next_rva in rows and next_rva<functions[func][1],"unclassified owned fallthrough",rva=at,origin=func)
        if op in ("call","jmp") or op.startswith("j"):
            if args.startswith("*"):
                reg=args[1:]
                require(op=="call" and prior is not None and prior[0]+len(prior[4]["bytes"])==at
                        and prior[2]=="movq" and prior[5]==func and at not in labels.values(),
                        "unsupported indirect control source",rva=at)
                m=re.fullmatch(r"(__imp_[\w]+)\(%rip\),\s*(%\w+)",prior[3])
                if not m:
                    evidence.append(field_dispatch(code,labels,functions,private,at))
                    prior=(at,line,op,args,ins,func)
                    continue
                require(m[2]==reg and m[1] in lookup,"indirect call import load",rva=at)
                target=lookup[m[1]]
                if target in slots:
                    spellings={t["public_symbol"]:t["symbol"] for t in thunks if t["slot"]==target}
                    agree(slots[target],spellings.get(m[1][6:],m[1][6:]),"indirect call import identity",rva=at)
                    kind="import slot"
                else:
                    # Some CRT compatibility names denote an initialized pointer
                    # inside the image. Its bytes and COFF fixup are checked below.
                    referent=syms.get(m[1][6:])
                    require(referent in rows and target in base_fixups and not pe.section(target,8)["flags"]&0x20000000,
                            "unclassified indirect call slot",rva=at,slot=target)
                    agree(pe.values(target,"<Q")[0],pe.base+referent,"initialized CRT call pointer",rva=target)
                    kind="image pointer initializer"
            else:
                target=address(args,lookup)
                require(target in rows and pe.section(target,1)["flags"]&0x20000000,"branch to non-instruction",rva=at,target=target)
                if op!="call":
                    begin,end=functions[func]
                    require(begin<=target<end,"branch leaves owned procedure",rva=at,target=target)
                kind="direct"
            evidence.append({"rva":at,"kind":kind,"operation":op,"target_rva":target})
        prior=(at,line,op,args,ins,func)
    return evidence


# M2 planning only. No strict caller selects this entry.
def _census_field(value):
    """Apply the same reversible string policy at the sole output boundary."""
    if isinstance(value, dict):
        # Keys are fixed stage, unit and schema names. Only values carry input.
        return {key: _census_field(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_census_field(item) for item in value]
    if isinstance(value, str) and re.search(
            r"MATCH|INCOMPLETE|CAPPED|ATTESTED|VERDICT|\b(?:PASS|FAIL|ERROR|OK|STATUS)\b", value, re.I):
        return {"utf8_hex": value.encode("utf-8").hex()}
    return value


def _census_row(source, line, stage):
    """Use the strict reader's line framing, preserving original whitespace."""
    from image import _ASCII_BREAKS, _UTF8_BREAKS
    text = line if isinstance(line, str) else None
    number = line if type(line) is int and line > 0 else None
    if source is None or (number is None and text is None):
        return number, text
    breaks, encoding = (_UTF8_BREAKS, "utf-8") if stage == "map" else (_ASCII_BREAKS, "ascii")
    # dump_rows gives the offending string, not its index. The first identical
    # malformed instruction row necessarily stops that deterministic parser.
    target = text.encode(encoding) if text is not None else None
    start = 0
    for index in range(1, 200_001):
        if start >= len(source):
            break
        end = breaks.search(source, start)
        stop = end.start() if end else len(source)
        if index == number or (target is not None and source[start:stop] == target):
            raw = source[start:stop]
            try:
                return index, raw.decode(encoding)
            except UnicodeDecodeError:
                return index, {"bytes_hex": raw.hex()}
        if end is None:
            break
        start = end.end()
    return number, text


def _census_pending(action):
    # Inspect the registration, never execute it or guess from the last cursor.
    # check_literal captures number and at. check_line's resolved captures where.
    cells = dict(zip(action.__code__.co_freevars, action.__closure__ or ()))
    if "where" in cells:
        where = cells["where"].cell_contents
        return where.get("line"), where.get("rva")
    if "number" in cells and "at" in cells:
        return cells["number"].cell_contents, cells["at"].cell_contents
    return None, None


def _census_collection(error, record, line, rva):
    frame = error.__traceback__
    while frame is not None:
        code = frame.tb_frame.f_code
        if code is collect.__code__:
            here = frame.tb_frame.f_locals
            if record.get("check") == "unresolved assembly expression":
                actions = here["pending"].get(record.get("expression"))
                if actions:
                    return _census_pending(actions[0])
                # An immediate reference may still have an inner check frame.
                line, rva = None, None
            elif isinstance(error, SyntaxError) and here.get("op") == ".ascii":
                line, rva = here.get("line"), here.get("at")
            elif line is not None and line == here.get("line") and rva is None:
                rva = here["cursor"].get(here["section"])
        elif code in collect.__code__.co_consts and code.co_name in ("check_line", "check_literal"):
            here = frame.tb_frame.f_locals
            line = here["number"]
            if rva is None:
                rva = here["at"]
        frame = frame.tb_next
    return line, rva


def _census_refusal(error, mode, unit, stage, source, trace, pe):
    record = getattr(error, "record", {})
    line, rva = record.get("line"), record.get("rva")
    if stage == "collect":
        line, rva = _census_collection(error, record, line, rva)
    # An inner callback check can cite a different instruction from the edge.
    if trace is not None and rva is not None and line is None:
        for at, number, *_ in trace[1]:
            if at == rva:
                line = number
                break
        if line is None:
            for at, _, literal, number in trace[2]:
                size = literal[0] if isinstance(literal, tuple) else len(literal)
                if at <= rva < at + size:
                    line = number
                    break
    number, raw = _census_row(source, line, stage)
    if stage == "decode" and rva is None and isinstance(raw, str):
        address = re.match(r"^\s*([0-9a-fA-F]{16}):", raw)
        if address and pe.base <= int(address[1], 16) < pe.base + pe.size:
            rva = int(address[1], 16) - pe.base
    return dict(mode=mode, unit=unit, stage=stage, line=number, rva=rva, raw_text=raw,
                check=record.get("check", type(error).__name__))


def census(mode, image_bytes, map_bytes, disassembly, units, *, definitions=None, thunks=()):
    """Inventory first refusals. units maps each stem to (GNU listing, COFF bytes)."""
    import struct
    from assembly import dump_rows
    from image import COFF, PE, GateError, bound
    from production import UNITS, link_bytes, parse_map

    if mode not in ("production", "development"):
        raise ValueError("unknown reader mode")
    if len(UNITS) != 7 or len(units) != 7 or any(u not in units for u in UNITS):
        raise ValueError("expected the seven M2 units")
    notes = []
    result = dict(mode=mode, stages={}, refusals=notes)

    def run(name, dependencies, action):
        missing = [key for key in dependencies if key not in values]
        if missing:
            log["blocked_by"][name] = missing
            return
        log["attempted"].append(name)
        try:
            values[name] = action(*(values[key] for key in dependencies))
        except (GateError, ValueError, KeyError, IndexError, OverflowError, SyntaxError, struct.error) as error:
            origin = disassembly if name == "decode" else map_bytes if name == "map" else source
            notes.append(_census_refusal(error, mode, unit, name, origin,
                                         values.get("collect"), values.get("pe")))

    def exception_rows(pe):
        start, length = pe.dirs[3]
        require(length % 12 == 0, "exception row extent", rva=start)
        bound(length // 12, 200_000, "exception rows")
        rows = {}
        for offset in range(0, length, 12):
            begin, end, unwind = pe.values(start + offset, "<III")
            require(begin not in rows, "duplicate exception start", rva=begin)
            rows[begin] = (end, unwind)
        return rows

    def contributions(mapping):
        own = {}
        for part in mapping[0]:
            if part["owner"] == owner and part["rva"] >= 0:
                name = part["section"]
                require(name not in own, "ambiguous owner/section contribution", rva=part["rva"])
                own[name] = part
        require(".text" in own, "missing text contribution")
        return own

    def linked(pe, obj, own, mapping, relocs):
        return link_bytes(pe, obj, own[".text"], own, mapping[1], relocs, definitions or {})[0]

    def text_bytes(pe, own, data):
        start = own[".text"]["rva"]
        mismatch_bytes(pe.read(start, len(data)), data, ".text", start, owner)

    def edges(trace, mapping, rows, imports, pe, relocs, obj):
        labels, code, literals, functions, _, _ = trace
        escaped = set()
        for _, _, item, _ in literals:
            if isinstance(item, tuple):
                escaped.update(re.findall(r"[.$A-Za-z_][\w.$]*", item[1]))
        private = set(functions) - set(obj.symbols) - escaped
        control_edges(code, labels, mapping[1], rows, functions, imports, pe, relocs, thunks, private)

    def text_suffix(trace, own, rows, pe):
        at = trace[5][".text"]
        end = own[".text"]["rva"] + own[".text"]["size"]
        for _ in range(len(rows) + 1):
            if at >= end:
                break
            require(at in rows and rows[at]["op"] == "nop", "unclassified owned executable suffix", rva=at)
            data = rows[at]["bytes"]
            require(data, "empty instruction", rva=at)
            mismatch_bytes(pe.read(at, len(data)), data, ".text", at, owner)
            at += len(data)
        agree(at, end, "owned instruction boundary", rva=at)

    def rdata_suffix(trace, own, pe):
        if ".rdata" in own:
            at = trace[5][".rdata"]
            end = own[".rdata"]["rva"] + own[".rdata"]["size"]
            if at < end:
                mismatch_bytes(pe.read(at, end - at), bytes(end - at), ".rdata", at, owner)

    unit, source, values = "image", None, {}
    log = result["stages"][unit] = dict(attempted=[], blocked_by={})
    run("pe", (), lambda: PE(image_bytes))
    run("decode", ("pe",), lambda pe: dump_rows(disassembly, pe.base))
    run("map", ("pe",), lambda pe: parse_map(map_bytes, pe.base))
    run("exceptions", ("pe",), exception_rows)
    run("relocations", ("pe",), lambda pe: set(pe.relocations()))
    run("imports", ("pe",), lambda pe: pe.imports())
    shared = values
    for unit in UNITS:
        source, objdata = units[unit]
        owner = unit + ".o"
        values = shared.copy()
        log = result["stages"][unit] = dict(attempted=[], blocked_by={})
        run("coff", (), lambda: COFF(objdata))
        run("contributions", ("map",), contributions)
        run("link_text", ("pe", "coff", "contributions", "map", "relocations"), linked)
        run("text_bytes", ("pe", "contributions", "link_text"), text_bytes)
        run("collect", ("coff", "contributions", "decode", "pe", "link_text", "map", "exceptions"),
            lambda obj, own, rows, pe, data, mapping, ex:
                collect(source, obj, own, rows, pe, owner, data, mapping[1], ex))
        # A bad object, a failed shared stage or an earlier assembly error
        # can hide a later reference. Scan the source independently in that
        # case only. Never retry collection or supply a missing trace.
        if ("collect" not in values and _PROBE.encode("ascii") in source
                and not any(r["unit"] == unit and r["check"] == _PROBE_CHECK for r in notes)):
            run("stack_probe", (), lambda: _probe_only(source, owner))
        run("compare_source", ("pe", "collect", "contributions", "map", "exceptions"),
            lambda pe, trace, own, mapping, ex: compare_source(pe, owner, trace, own, mapping[1], ex))
        run("check_unwind", ("pe", "collect", "exceptions"),
            lambda pe, trace, ex: check_unwind(pe, trace[3], trace[4], ex))
        run("control_edges", ("collect", "map", "decode", "imports", "pe", "relocations", "coff"), edges)
        run("text_suffix", ("collect", "contributions", "decode", "pe"), text_suffix)
        run("rdata_suffix", ("collect", "contributions", "pe"), rdata_suffix)
    return _census_field(result)
