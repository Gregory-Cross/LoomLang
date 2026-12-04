"""Passive machine comparison for six-unit regular M1 builds."""
import struct
from production_profile import decide, MANIFEST_OBJECT, resolved_import
from bisect import bisect_left
import re
from pathlib import Path

from assembly import dump_rows, mismatch_bytes
from image import PE, cstring, GateError, agree, agree_selection, checked_file, digest, frontier, require, text_lines
from linkdata import file_layout
from production_assembly import collect, compare_source, check_unwind, control_edges
from production_build import UNITS, validate
from production_objects import ARCHIVE, object_sources, parse_map, trace_files
from production_headers import compare_header_field, compare_headers, pe_header_rows
from production_ranges import REGIONS, admit_contribution, classify_ranges


def link_bytes(pe, obj, part, own, symbols, relocs, definitions):
    src=obj.sections[part["section"]];start=part["rva"];out=bytearray(src["bytes"])
    agree(len(out),part["size"],"object contribution size",rva=start,owner=part["owner"])
    pos=0;fixups=[]
    for off,kind,(symbol,idx,val) in sorted(src["relocs"]):
        require(kind in (1,2,3,4,5,6,7,8,9),"unmodelled production COFF relocation",rva=start+off,kind=kind)
        width=8 if kind==1 else 4
        require(pos<=off and off+width<=len(out),"overlapping or truncated production fixup",rva=start+off)
        pos=off+width;addend=int.from_bytes(out[off:pos],"little",signed=True)
        if idx>0:
            name=obj.names[idx]
            require(name in own,"unmapped COFF relocation section",rva=start+off,target=name)
            dest=own[name]["rva"]+val
        else:
            require(idx==0 and symbol in symbols,"unresolved production COFF symbol",rva=start+off,target=symbol)
            dest=symbols[symbol]
            if val:
                common=own.get("COMMON")
                require((common and common["rva"]<=dest and dest+val<=common["rva"]+common["size"]) or definitions.get((symbol,dest),0)>=val,
                        "COMMON symbol allocation",symbol=symbol,rva=dest)
        place=start+off
        if kind in (1,2):
            require(kind==1 and place in relocs,"absolute relocation missing from loader table",rva=place)
            value=pe.base+dest+addend
        elif kind==3:
            value=dest+addend
        else:
            value=dest+addend-(place+4+(kind-4))
        require((-(1<<31)<=value<(1<<31)) if kind>=4 else 0<=value<1<<(width*8),
                "production relocation overflow",rva=place)
        out[off:pos]=(value%(1<<(width*8))).to_bytes(width,"little")
        fixups.append((place,kind))
    return out,fixups


def relocation_directory(fixups):
    pages={}
    for rva in sorted(fixups):
        pages.setdefault(rva & ~4095,[]).append(0xa000+(rva & 4095))
    data=bytearray()
    for page,words in pages.items():
        if len(words)%2:words.append(0)
        data.extend(struct.pack("<II",page,8+2*len(words)))
        data.extend(struct.pack("<"+"H"*len(words),*words))
    return bytes(data)


def literal_rows(pe):
    words=[]
    seen=set()
    sections = [sec for sec in pe.sections if sec["name"] not in REGIONS]
    mapped = {}
    def admit(line):
        m=re.fullmatch(r"\s+0x([\da-fA-F]+)\s+0x4\s+LONG 0x([\da-fA-F]+)\s*",line)
        if m:
            rva, value = int(m[1],16)-pe.base, int(m[2],16)&0xffffffff
            # These are the same section intervals and mapped bytes used by the
            # final ledger. Other sections use their own original COFF evidence.
            for section in sections:
                offset = rva - section["rva"]
                if 0 <= offset < section["size"]:
                    require(offset+4 <= section["size"] and rva not in seen,
                            "production map overlap or crossing", section=section["name"],rva=rva)
                    seen.add(rva)
                    name = section["name"]
                    if name not in mapped:
                        mapped[name] = pe.mapped_section(section)
                    mismatch_bytes(mapped[name][offset:offset+4],value.to_bytes(4,"little"),name,rva,"linker literal",rva)
                    break
            words.append(dict(section="LONG",rva=rva,size=4,owner="linker literal",value=value))
    return admit, words


def map_literals(data, pe):
    admit, words = literal_rows(pe)
    for line in text_lines(data,"utf-8",200000,"production map literals"):
        admit(line)
    return words


def compare_production(plan, report, pe, image_bytes, disasm):
    decision = decide(plan, pe)
    held,provenance=validate(plan,report)
    data=checked_file(report["outputs"][plan["map"]])
    # All three views of the same map settle the current line before any view
    # can request a successor. Standalone readers retain their own allowances.
    header_admit, header_witnesses = pe_header_rows(pe)
    literal_admit, words = literal_rows(pe)
    header_lines = text_lines(data,"utf-8",200000,"production header map lines")
    literal_lines = text_lines(data,"utf-8",200000,"production map literals")
    regions = {sec["name"]:sec for sec in pe.sections if sec["name"] in REGIONS}
    region_rows = {name:[] for name in regions}
    destinations = {}
    ordinary = [(sec,[]) for sec in pe.sections if sec["name"] not in REGIONS]
    def register(part):
        if part is None or not part["size"]:
            return
        if part["section"] not in ("LONG","*fill*"):
            admit_contribution(pe,part,regions,region_rows,destinations)
        start = part["rva"]
        for sec, entries in ordinary:
            if not (sec["rva"] <= start < sec["rva"]+sec["size"]):
                continue
            end = start+part["size"]
            index = bisect_left(entries,(start,))
            require(end <= sec["rva"]+sec["size"] and (not index or entries[index-1][1] <= start),
                    "production map overlap or crossing",section=sec["name"],rva=start)
            if index < len(entries):
                require(end <= entries[index][0],"production map overlap or crossing",section=sec["name"],rva=entries[index][0])
            entries.insert(index,(start,end))
            break
    expected_files = {Path(name).resolve() for name in report["link_preservation"]["actual_files"]}
    trace_members = set()
    trace = trace_files(report, trace_members)
    load_count = 0
    def check_load(path, number):
        nonlocal load_count
        if path != "dll stuff":
            selected = (Path(report["cwd"])/path).resolve()
            if selected not in expected_files:
                agree_selection(str(selected),None,"link map file selection",line=number)
            actual = next(trace,None)
            agree_selection(str(actual) if actual is not None else None,str(selected),"link trace file order",index=load_count)
            load_count += 1

    owner_sections = set()
    def finish_map_line(number,part):
        if part is not None and part["rva"] >= 0:
            owner = part["owner"]
            member = ARCHIVE.fullmatch(owner)
            if member or owner.endswith(".o"):
                source = (Path(report["cwd"])/(member[1] if member else owner)).resolve()
                require(source in expected_files,"selected archive member" if member else "selected link object",owner=owner)
                key = owner,part["section"]
                require(key not in owner_sections,"ambiguous owner/section contribution",owner=owner,section=part["section"])
                owner_sections.add(key)
        register(part)
        header_admit(number, next(header_lines))
        prior = len(words)
        literal_admit(next(literal_lines))
        if len(words) != prior:
            register(words[-1])
    def check_entry(name,rva):
        if name == plan.get("entry"):
            nt = int.from_bytes(pe.data[60:64], "little")
            compare_header_field(pe,nt+40,4,"AddressOfEntryPoint",rva,map_symbol=name)
    parts,symbols,loads,fills=parse_map(data,pe.base,finish_map_line,check_load,check_entry)
    checksum_issues = []
    header_ranges = compare_headers(pe, data, plan["entry"], symbols[plan["entry"]], checksum_issues, header_witnesses)
    extra_trace = next(trace,None)
    if extra_trace is not None:
        agree_selection(str(extra_trace),None,"link trace file order",index=load_count)
    objects,bindings=object_sources(report,held,parts,loads,trace_members)
    agree(pe.entry,symbols[plan["entry"]],"production entry RVA")
    def inspect_slot(slot):
        require(slot["module"] in plan["system_modules"],"unbound production import module",module=slot["module"])
    imports = pe.matched_imports(plan["imports"], "production import selection", inspect_slot, ordinals=True)
    resource = [part for part in parts if part["section"] == ".rsrc" and part["size"]]
    require(len(resource) == 1, "single default manifest contribution")
    part = resource[0]
    agree((part["rva"], part["size"]), pe.dirs[2], "default manifest contribution extent")
    agree(bindings[part["owner"]], MANIFEST_OBJECT, "default manifest source object")
    agree(plan["unresolved_disk_imports"],[],"unresolved production import module")
    for name in sorted({row["module"] for row in imports}):
        require(name in plan["system_modules"],"unbound production import module",module=name)
    disk_modules = {}
    for name,item in plan["system_modules"].items():
        agree(Path(item["path"]).name.lower(),name,"production disk module name")
        dependency = PE(checked_file(item))
        disk_modules[name] = dependency, {"base": dependency.base, "sha256": item["sha256"]}
    import_targets = []
    for slot in imports:
        _, chain = resolved_import(disk_modules, slot["module"], slot["symbol"], production=True)
        import_targets.append({**slot, "kind": chain[-1]["kind"], "resolution": chain})
    for section in pe.sections:
        require(section["flags"] & 0xa0000000 != 0xa0000000,"writeable and executable main section",section=section["name"])
    relocs=set(pe.relocations());rows=dump_rows(disasm,pe.base)
    dirs=classify_ranges(pe,parts,symbols,objects)
    start,length=pe.dirs[3]
    ex={}
    # classify_ranges has already validated the complete ordered table.
    for offset in range(0,length,12):
        begin,end,unwind=pe.values(start+offset,"<III");ex[begin]=(end,unwind)
    by_owner={}
    for p in parts:
        if p["rva"]<0 or p["owner"] not in objects:continue
        own=by_owner.setdefault(p["owner"],{})
        require(p["section"] not in own,"ambiguous owner/section contribution",owner=p["owner"],section=p["section"])
        own[p["section"]]=p
    # Resolve discarded duplicate COMDATs only when the surviving external symbol
    # and the two original sections give the same bytes and relocation expressions.
    for owner,own in by_owner.items():
        obj=objects[owner]
        for name,source in obj.sections.items():
            if name in own or not source["flags"] & 0x1000 or not name.startswith(".rdata$.refptr."):
                continue
            label=name.split("$",1)[1]
            matches=[p for p in parts if p["section"]==name and p["rva"]==symbols.get(label)]
            if len(matches)!=1:continue
            retained=objects[matches[0]["owner"]].sections[name]
            if source["bytes"]==retained["bytes"] and source["relocs"]==retained["relocs"]:
                own[name]=matches[0]
    definitions={}
    for owner,locations in by_owner.items():
        obj=objects[owner]
        for symbol,(idx,offset) in obj.symbols.items():
            p=locations.get(obj.names[idx])
            if p and 0<=offset<p["size"]:
                definitions[symbol,p["rva"]+offset]=p["size"]-offset
    entries=[owner for owner,locations in by_owner.items() if (plan["entry"] in objects[owner].symbols
             and (plan["entry"],pe.entry) in definitions and Path(owner).name=="crt2.o")]
    require(len(entries)==1,"CRT entry ownership")
    startup=objects[entries[0]];idx,off=startup.symbols[plan["entry"]]
    agree(by_owner[entries[0]][startup.names[idx]]["rva"]+off,pe.entry,"startup object entry address")
    thunks=import_members(objects,by_owner,symbols,imports,pe)
    resources=resource_tree(pe)
    units={}
    for stem in UNITS:
        owner=stem+".o";own=by_owner[owner]
        source=checked_file(report["outputs"][stem+".s"])
        text_bytes,_=link_bytes(pe,objects[owner],own[".text"],own,symbols,relocs,definitions)
        trace=collect(source,objects[owner],own,rows,pe,owner,text_bytes,symbols,ex)
        labels,code,literals,functions,unwind,cursor=trace
        for name,kind in plan["objects"][owner]["symbols"].items():
            require(name in labels and (kind=="code" and name in functions or kind=="data" and name not in functions),
                    "production planned assembly symbol",unit=owner,symbol=name)
        for name in functions:
            require(plan["objects"][owner]["symbols"].get(name)=="code","unplanned owned function",unit=owner,symbol=name)
        result=compare_source(pe,owner,trace,own,symbols,ex)
        escaped=set()
        for _,_,item,_ in literals:
            if isinstance(item,tuple):
                expr=item[1]
                escaped.update(re.findall(r"[.$A-Za-z_][\w.$]*",expr))
        result["control_edges"]=control_edges(code,labels,symbols,rows,functions,imports,pe,relocs,thunks,set(functions)-set(objects[owner].symbols)-escaped)
        for section in (".text",".rdata"):
            if section not in own:continue
            at=cursor[section];end=own[section]["rva"]+own[section]["size"]
            while at<end and section==".text":
                require(at in rows and rows[at]["op"]=="nop","unclassified owned executable suffix",unit=owner,rva=at)
                ins=rows[at]["bytes"];mismatch_bytes(pe.read(at,len(ins)),ins,section,at,owner);at+=len(ins)
            if section==".text":agree(at,end,"owned instruction boundary",unit=owner)
            elif at<end:mismatch_bytes(pe.read(at,end-at),bytes(end-at),section,at,owner)
        units[owner]=result
    ledger=[];fixups=set();problems=[]
    for sec in pe.sections:
        name=sec["name"];lo=sec["rva"];hi=lo+sec["size"];raw=pe.mapped_section(sec)
        if name in REGIONS:
            for r in dirs["ranges"]:
                if r["section"]!=name or r["rva"] is None:continue
                z=dict(r);z["basis"]=z.pop("class");z["class"]="uncovered" if z["basis"]=="uncovered" else "compared"
                if z["class"]=="uncovered":problems.append({"status":"INCOMPLETE","check":z["reason"],"rva":z["rva"]})
                ledger.append(z)
            continue
        at=lo
        reg=sorted((p for p in [*parts,*fills,*words] if p["size"] and lo<=p["rva"]<hi),key=lambda p:p["rva"])
        def gap(a,b):
            row=dict(section=name,rva=a,size=b-a,owner=None,**{"class":"uncovered","basis":"no corresponding map contribution"})
            ledger.append(row);problems.append(dict(status="INCOMPLETE",check=row["basis"],section=name,rva=a))
        for p in reg:
            a=p["rva"];b=a+p["size"];owner=p["owner"]
            require(at<=a and b<=hi,"production map overlap or crossing",section=name,rva=a)
            if at<a:gap(at,a)
            z={"section":name,"rva":a,"size":b-a,"owner":owner,"input_section":p["section"],"class":"compared"}
            try:
                actual=raw[a-lo:b-lo]
                if p["section"]=="LONG":
                    expected=p["value"].to_bytes(4,"little");basis="linker literal"
                elif p["section"]=="*fill*":
                    basis="linker fill"
                    if sec["flags"]&0x20000000:
                        pos=a
                        while pos<b:
                            require(pos in rows and rows[pos]["op"]=="nop","executable linker fill",rva=pos)
                            ins=rows[pos]["bytes"];mismatch_bytes(pe.read(pos,len(ins)),ins,name,pos,"linker fill",a);pos+=len(ins)
                        agree(pos,b,"executable fill boundary")
                        expected=actual
                    else:
                        expected=bytes(b-a)
                elif p["section"]=="COMMON" and name==".bss":
                    expected=bytes(b-a);basis="zero-initialized COMMON allocation"
                elif owner=="dll stuff" and name==".reloc":
                    agree((a,b-a),tuple(pe.dirs[5]),"linker relocation directory")
                    basis="linker relocation directory from original COFF fixups";expected=relocation_directory(fixups)
                else:
                    require(owner in objects and p["section"] in objects[owner].sections,"missing original object contribution",rva=a,owner=owner)
                    expected,fix=link_bytes(pe,objects[owner],p,by_owner[owner],symbols,relocs,definitions)
                    fixups.update(place for place,kind in fix if kind==1)
                    basis="relocated original COFF contribution"
                mismatch_bytes(actual,expected,name,a,owner or basis,a)
                z["basis"]=basis
            except GateError as fault:
                f=dict(fault.record);f.setdefault("section",name);f.setdefault("rva",a)
                if f.get("location_kind")=="byte":f["file_offset"]=pe.offset(f["rva"],1) if f["rva"]-lo<sec["raw_size"] else None
                problems.append(f);z.update({"class":"uncovered","basis":f})
            ledger.append(z);at=b
        if at<hi:gap(at,hi)
    layout=file_layout(pe)
    # The same header spans are mapped at their file offsets. COFF tail tables are file-only.
    for item in layout["raw"]:
        if item["class"] == "PE headers":
            ledger.extend(header_ranges)
        elif item["class"]!="section content":
            ledger.append({"section":item.get("section"),"rva":None,"file_offset":item["offset"],
                           "size":item["bytes"],"class":"compared" if item["class"]=="zero file alignment" else "trusted",
                           "basis":item["class"]})
    extra=sorted(relocs-fixups)
    if extra:problems.append({"status":"INCOMPLETE","check":"unattributed loader relocation","rva":extra[0],"count":len(extra)})
    load_only=[{"section":v["section"],"rva":v["rva"]+v["content"],"size":v["padding"],
                "class":"uncovered","basis":"alignment beyond logical content; actual memory requires a loaded child"}
               for v in layout["virtual"] if v["padding"]]
    problems.extend(checksum_issues)
    first=problems[0] if problems else {"status":"MATCH"}
    return {**first,"directory_decision":decision,"scope":plan["profile"],"image_sha256":digest(image_bytes),"dump_sha256":digest(disasm),
            "provenance":provenance,"objects":bindings,"owned_assembly":units,"directories":dirs["directories"],
            "imports":imports,"import_targets":import_targets,"original_import_thunks":thunks,"resources":resources,"load_only_ranges":load_only,"disk_modules":plan["system_modules"],"ranges":ledger,"issues":problems,"entry_rva":pe.entry,"entry_owner":entries[0],"file_layout":layout}

def import_members(objects, by_owner, symbols, imports, pe):
    slots={row["rva"]:row["symbol"] for row in imports}
    found=[]
    for owner,obj in objects.items():
        text=obj.sections.get(".text")
        if ".idata$5" not in obj.sections or not text or not text["bytes"]:continue
        require(text["bytes"]==bytes.fromhex("ff25000000009090") and len(text["relocs"])==1,
                "unsupported original production import thunk",owner=owner)
        off,kind,(sym,idx,val)=text["relocs"][0]
        require(off==2 and kind==4 and sym.startswith("__imp_") and idx>0 and val==0
                and obj.names[idx]==".idata$5" and obj.symbols.get(sym)==(idx,val),
                "production import thunk relocation",owner=owner)
        target=sym[6:];at=by_owner[owner][".text"]["rva"];slot=by_owner[owner][".idata$5"]["rva"]
        require(obj.symbols.get(target)==(text["index"],0) and symbols.get(target)==at and symbols.get(sym)==slot,
                "production import thunk and slot symbols",owner=owner)
        names=obj.sections[".idata$6"];spelling=cstring(names["bytes"],2,len(names["bytes"]))
        for key in (".idata$4",".idata$5"):
            entry=obj.sections[key]
            agree(entry["relocs"],[(0,3,(".idata$6",names["index"],0))],
                  "original import-name relocation",owner=owner,section=key)
            agree(entry["bytes"],bytes(8),"original import-name addend",owner=owner,section=key)
        head=obj.sections[".idata$7"]["relocs"]
        require(len(head)==1 and head[0][:2]==(0,3) and head[0][2][1:]==(0,0),
                "original import descriptor relocation",owner=owner)
        descriptor=symbols[head[0][2][0]];lookup,_,_,dll,iat=pe.values(descriptor,"<IIIII")
        require(pe.dirs[1][0]<=descriptor and descriptor+20<=sum(pe.dirs[1])
                and (descriptor-pe.dirs[1][0])%20==0 and slot>=iat,
                "original import descriptor bounds",owner=owner,rva=descriptor)
        agree(by_owner[owner][".idata$4"]["rva"],lookup+slot-iat,"lookup and IAT slot index",owner=owner)
        agree(slots.get(slot),spelling,"production import selection by original member",owner=owner,rva=slot)
        dllname=pe.name(dll).lower()
        require(any(x["rva"]==slot and x["module"]==dllname for x in imports),"original import module",owner=owner)
        require(pe.dirs[12][0]<=slot and slot+8<=sum(pe.dirs[12]),"slot outside IAT directory",rva=slot)
        found.append({"thunk":at,"owner":owner,"slot":slot,"public_symbol":target,"symbol":spelling,"module":dllname})
    return found

def resource_tree(pe):
    start, size = pe.dirs[2]

    def read(offset, length):
        require(0 <= offset <= size and 0 <= length <= size-offset,
                "resource reference outside directory", rva=start+offset)
        return pe.read(start+offset, length)

    def children(off, header, path, parents):
        named, ids = struct.unpack_from("<HH", header, 12)
        seen = set()
        for i in range(named + ids):
            pos = off + 16 + 8*i
            key, pointer = struct.unpack("<II", read(pos, 8))
            # Only the pointer is needed to establish backing for this candidate.
            yield pointer, path, parents, (key, i < named, seen, pos)

    stack = [iter([(0x80000000, (), frozenset(), None)])]

    def candidates():
        while stack:
            try:
                pointer, path, parents, edge = next(stack[-1])
            except StopIteration:
                stack.pop()
                continue
            off = pointer & 0x7fffffff
            yield off, bool(pointer & 0x80000000), read(off, 16), path, parents, edge

    leaves = []
    entries = frontier(candidates(), 200000, "production resource entries")
    for index, (off, is_dir, raw, path, parents, edge) in enumerate(entries):
        try:
            if edge is not None:
                key, named, seen, pos = edge
                agree(bool(key & 0x80000000), named, "resource key kind", rva=start+pos)
                if named:
                    name_offset = key & 0x7fffffff
                    units = int.from_bytes(read(name_offset, 2), "little")
                    key = ("name_units", read(name_offset+2, 2*units).hex())
                require(key not in seen, "duplicate resource key", rva=start+pos)
                seen.add(key)
                path = (*path, key)
            if is_dir:
                require(len(path) < 3 and off not in parents, "resource tree depth or cycle", rva=start+off)
                stack.append(children(off, raw, path, parents | {off}))
            else:
                require(len(path) == 3, "resource leaf depth", rva=start+off)
                va, n, cp, reserved = struct.unpack("<IIII", raw)
                agree(reserved, 0, "resource reserved field", rva=start+off)
                leaves.append(dict(selectors=path, rva=va, size=n, code_page=cp, sha256=digest(read(va-start,n))))
        except GateError as fault:
            fault.record.setdefault("index", index)
            raise
    require(leaves, "empty production resource directory")
    return leaves
