"""Compare the regular compiler's labelled GNU assembly with the final disassembly."""
import ast
import re
from typing import NamedTuple
from assembly import mismatch_bytes
from image import agree, require, text_lines

LABEL = re.compile(r"^[.$A-Za-z_][\w.$]*$")
SCALAR = {".quad":8,".long":4,".word":2,".byte":1}
SEH = {".seh_pushreg", ".seh_stackalloc", ".seh_setframe", ".seh_endprologue"}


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
            mismatch_bytes(pe.read(at,len(value)),value,section,at,"assembly line "+str(number),parts[section]["rva"])

    for line, text in enumerate(text_lines(data,"ascii",200_000,"assembler source lines"),1):
        text=text.strip()
        if not text:
            continue
        if text in (".text",".data",".bss") or text.startswith(".section "):
            section = text if text[0:8]!=".section" else text.split(None,1)[1].split(",")[0]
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
        words=text.split(None,1)
        op=words[0];arg=words[1] if len(words)==2 else ""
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
_ALIASES = {"cltq":"cdqe","jnb":"jae","movzbl":"movzx","movsbl":"movsx","movabsq":"mov"}
_BASE_OPS = {"mov","lea","cmp","test","add","sub","and","or","xor","imul","mul","not","push","pop","shr","sal","shl"}
_PLAIN = {"ret","nop","call","jmp","je","jne","ja","jb","jbe","jle","jg","jns","jno","sete","setne","pxor","movups"}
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


def instruction(op,arg,ins,symbols,defer_symbols=False):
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
    if name=="lea" and widths:widths[0]=0
    if name=="movups":widths=[128]*len(args)
    if name in ("sete","setne"):widths=[8]
    expect=[src_operand(t,w,symbols,defer_symbols) for t,w in zip(args,widths)]
    for operand,w in zip(expect,widths):
        if operand[0]=="reg" and op not in ("pxor","movq") and name not in ("call","jmp","shl","shr"):
            require(register_width(operand[1])==w,"source register width",opcode=op,register=operand[1])
    if name in ("shl","shr") and len(expect)==1:
        expect.insert(0,("imm",1))
    if name=="mul":expect.append(("reg","rax"))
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
        if value:mismatch_bytes(pe.read(at,len(value)),value,section,at,"assembly line "+str(line),parts[section]["rva"])
    for name,(start,end) in functions.items():
        require(name in labels and labels[name]==start,"assembly unwind entry label",symbol=name)
        require(start in exception_rows and exception_rows[start][0]==end,"assembly and exception function extent",origin=name,rva=start)
    return {"functions":functions,"labels":len(labels),"instructions":len(code),"literal_records":len(literals),
            "unwind_directives":len(unwind)}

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
