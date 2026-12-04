"""Close the finite callback selection used by the regular child field reader."""
import re
from collections import defaultdict
from image import agree, frontier, require

MEM=re.compile(r"(-?\d*)\(%(rbp|rsp)\)")
ADDRESS=re.compile(r"([.\w$]+)\(%rip\)")
UNKNOWN=None


def caller_table(prefix,functions,labels):
    """Interpret the straight-line initialization, tracking only known stack addresses,
    code pointers and exact integers. An unsupported write cannot preserve a fact."""
    regs={"%rsp":("stack",0)}
    slots={}
    def memory(arg):
        m=MEM.fullmatch(arg)
        if not m:return None
        base=regs.get("%"+m[2])
        return base[1]+int(m[1] or 0) if base and base[0]=="stack" else None
    def reg(arg):
        return {"%r8d":"%r8","%r9d":"%r9","%eax":"%rax","%edx":"%rdx","%ecx":"%rcx"}.get(arg,arg)
    def value(arg):
        if arg.startswith("$"):return ("integer",int(arg[1:],0))
        if arg.startswith("%"):return regs.get(reg(arg))
        return slots.get((memory(arg),8))
    for at,_,op,arg,_,func in prefix:
        args=[x.strip() for x in arg.split(",")]
        if op=="pushq" and regs.get("%rsp"):
            regs["%rsp"]=("stack",regs["%rsp"][1]-8);continue
        require(op in ("movb","movl","movq","leaq","addq","subq") and len(args)==2,
                "unsupported field-table initializer",rva=at,origin=func)
        src,dst=args;width={"movb":1,"movl":4}.get(op,8)
        if op=="leaq":
            k=memory(src);m=ADDRESS.fullmatch(src)
            v=("stack",k) if k is not None else ("code",labels[m[1]]) if m and m[1] in functions else UNKNOWN
        elif op in ("addq","subq"):
            prior=value(dst);n=value(src)
            v=(prior[0],prior[1]+(1 if op=="addq" else -1)*n[1]) if prior and n and n[0]=="integer" else UNKNOWN
        else:
            v=value(src)
        if width<8 and v:
            v=("integer",v[1]%(1<<(8*width))) if v[0]=="integer" else UNKNOWN
        if dst.startswith("%"):
            regs[reg(dst)]=v
        else:
            pos=memory(dst);require(pos is not None,"unresolved field-table store",rva=at)
            for addr,size in list(slots):
                if addr<pos+width and pos<addr+size:del slots[addr,size]
            slots[pos,width]=v
    base=regs.get("%rdx");size=regs.get("%r8")
    require(base and base[0]=="stack" and size and size[0]=="integer" and 0<size[1]<=32,
            "field-table address or count exceeds seen mask")
    targets=[]
    for i in range(size[1]):
        v=slots.get((base[1]+24*i+16,8))
        require(v and (v[0]=="code" or v==("integer",0)),"unclassified callback initializer",index=i,origin=func)
        targets.append(v[1])
    return targets


def field_dispatch(code,labels,functions,private,at):
    """Prove the index at the indirect call for every table initialized by a direct
    caller. Unknown branches take both successors. The two count comparisons and
    the null-field test refine this finite walk."""
    byfn=defaultdict(list)
    for row in code:byfn[row[5]].append(row)
    proc=next(fn for fn,(lo,hi) in functions.items() if lo<=at<hi)
    require(proc in private,"externally callable field dispatcher",origin=proc)
    tables=[]
    for fn,seq in byfn.items():
        for i,row in enumerate(seq):
            if re.search(r"(?<![\w.$])"+re.escape(proc)+r"(?![\w.$])",row[3]):
                require(row[2:4]==("call",proc),"field dispatcher address escapes",origin=fn,rva=row[0])
                tables.append((row[0],caller_table(seq[:i],functions,labels)))
    require(tables,"unknown field dispatcher callers")
    seq=byfn[proc];pos={r[0]:i for i,r in enumerate(seq)}
    ops=[(r[2],r[3]) for r in seq];i=pos[at]
    # Slots are determined by the spill instructions in this observed AMD64 layout.
    for reg,slot in (("%rdx","40(%rbp)"),("%r8","48(%rbp)")):
        stores=[j for j,(op,arg) in enumerate(ops) if arg.split(", ")[-1]==slot and op not in ("cmpq","testq")]
        require(len(stores)==1 and ops[stores[0]]==("movq",reg+", "+slot)
                and not any(op.startswith("j") or op=="call" for op,_ in ops[:stores[0]]),
                "field dispatcher argument spill",register=reg)
    idx="-24(%rbp)";writes={}
    for j,(op,arg) in enumerate(ops):
        if arg.split(", ")[-1]==idx and op not in ("cmpq","testq"):
            require((op,arg) in (("movq","$0, "+idx),("addq","$1, "+idx)),"unmodelled index write",rva=seq[j][0])
            writes[j]=0 if op=="movq" else 1
        require(not (op=="leaq" and arg.split(", ")[0] in (idx,"40(%rbp)","48(%rbp)")),"field dispatcher frame slot address escapes")
    index_address=[("movq",idx+", %rdx"),("movq","%rdx, %rax"),("addq","%rax, %rax"),
                   ("addq","%rdx, %rax"),("salq","$3, %rax"),("movq","%rax, %rdx"),
                   ("movq","40(%rbp), %rax"),("addq","%rdx, %rax")]
    access=index_address+[("movq","16(%rax), %rdx"),("movq","32(%rbp), %rax"),("movq","%rax, %rcx")]
    guard=index_address+[("movq","16(%rax), %rax"),("testq","%rax, %rax")]
    null=i-len(access)-1
    require(ops[i-len(access):i]==access and ops[i]==("call","*%rdx")
            and ops[null][0]=="je" and ops[null-len(guard):null]==guard,
            "unsupported field callback load",origin=proc,rva=at)
    protected={seq[j][0] for j in range(null-len(guard)+1,i+1)}
    reachable=set();total=0
    for origin,table in tables:
        n=len(table);seen=set()
        def successors(j,index):
            op,arg=ops[j]
            if j in writes:index=0 if writes[j]==0 else index+1 if index is not None else None
            require(index is None or 0<=index<=n,"field index exceeds caller count",caller=origin,rva=seq[j][0])
            if j==i:
                require(index is not None and index<n and table[index],"unclassified field callback target",caller=origin,rva=at)
                reachable.add(table[index])
            if op=="ret":return
            if op.startswith("j"):
                dest=labels.get(arg)
                require(dest in pos and dest not in protected,"branch bypasses field callback load",rva=seq[j][0])
                take=None
                if op=="jmp":take=True
                elif j==null:
                    require(index is not None and index<n,"field lookup out of bounds",caller=origin)
                    take=not table[index]
                elif ops[max(0,j-2):j]==[("movq",idx+", %rax"),("cmpq","48(%rbp), %rax")] and op in ("je","jnb"):
                    require(index is not None and seq[j][0] not in labels.values() and seq[j-1][0] not in labels.values(),"field index test predecessor")
                    take=index==n if op=="je" else index>=n
                if take is not True:
                    require(j+1<len(seq),"field dispatcher fallthrough",rva=seq[j][0])
                if take is not False:
                    yield pos[dest],index
                if take is True:
                    return
            else:
                require(j+1<len(seq),"field dispatcher fallthrough",rva=seq[j][0])
            yield j+1,index
        def states():
            stack=[iter([(0,None)])]
            while stack:
                try:state=next(stack[-1])
                except StopIteration:
                    stack.pop();continue
                if state in seen:continue
                yield state
                seen.add(state);stack.append(successors(*state))
        total+=sum(1 for _ in frontier(states(),200000,"field dispatcher states"))
    require(reachable,"no field callback selected",rva=at)
    return {"rva":at,"operation":"call","kind":"field callback","target_rvas":sorted(reachable),
            "callers":[{"rva":k,"field_targets":v} for k,v in tables],"enumerated_states":total}
