"""Check the emitted private C dialect against the selected instructions and occurrence data."""
import re

from m1_inputs import Refusal, require


def span(source, interval, role, coordinates):
    left, right = interval["start"], interval["end"]
    if type(left) is not int or type(right) is not int or not 0 <= left < right <= len(source):
        raise Refusal(role, "nonempty half-open source interval", interval, **coordinates)
    return source[left:right]


def native_index(token, role, coordinates):
    match = re.fullmatch(rb"\(\(size_t\)([0-9]+)ULL\)", token)
    if not match:
        raise Refusal(role, "native size_t index", token.decode("ascii"), **coordinates)
    return int(match[1])


def string_value(text, role, coords):
    if not re.fullmatch(rb'"(?:[^"\\\r\n]|\\[0-7]{3})*"', text):
        raise Refusal(role, "quoted UTF-8 bytes", text.decode("ascii"), **coords)
    raw = re.sub(rb"\\([0-7]{3})", lambda m: bytes([int(m[1], 8)]), text[1:-1])
    if b"\0" in raw:
        raise Refusal(role, "UTF-8 text without NUL", raw.hex(), **coords)
    return raw.decode("utf-8")


def check_image(form, labels, profile, source, mapping):
    tables = mapping["tables"]
    definitions = mapping["definitions"]
    require("map.definition.count", len(form["defs"]), len(definitions))
    for d, arity, body, exit_op in form["defs"]:
        item = definitions[d]
        coords = {"definition":d}
        unique = "loom_m1_" + form["subject"] + "_d" + str(d)
        require("map.function.identity", unique, item["symbol"], **coords)
        signature = span(source, item["prototype_range"], "map.function.prototype", coords)
        require("map.function.prototype", item["prototype"], signature.decode(), **coords)
        if (b"static void " + unique.encode() + b"(") not in signature:
            raise Refusal("map.function.symbol", unique, signature.decode(), **coords)
        fields = item["table_fields"]
        def text(key):
            return span(source, fields[key], "image."+key, coords)
        require("image.definition.label", labels["definitions"][d]["label"],
                string_value(text("label"), "image.definition.label", coords), **coords)
        require("image.arity", arity, native_index(text("arity"), "image.arity", coords), **coords)
        for slot, name in enumerate(labels["definitions"][d]["parameters"]):
            require("image.formal", name, string_value(text("parameter_"+str(slot)), "image.formal", coords),
                    slot=slot, **coords)
        if arity == 1:
            require("image.unused-formal", "NULL", text("parameter_1").decode(), **coords)

    operands = {}
    for d, arity, body, exit_op in form["defs"]:
        temps = {}
        for command in body:
            if command[0] == "enter":
                operands[command[1]] = (0, [])
            else:
                op, temp, origin, operand = command[:4]
                children = [temps[t] for t in command[4]] if op == "call" else []
                operands[origin] = (operand, children)
                temps[temp] = origin
    origin_rows = tables["origins"]["rows"]
    require("image.origin-count", len(form["origins"]), len(origin_rows))
    for i, (d,site,op,path) in enumerate(form["origins"]):
        row = origin_rows[i]
        coords = dict(definition=d, site=site, origin=i)
        fields = row["fields"]
        def field(key):
            return span(source, fields[key], "image."+key, coords)
        require("map.origin", [i,d,site,op,path], [row[k] for k in ("index","definition","site","opcode","path")], **coords)
        require("image.origin.opcode", "M1_"+op.upper(), field("opcode").decode(), **coords)
        require("image.origin.definition", d, native_index(field("definition"),"image.definition",coords), **coords)
        for key, label in zip(("occurrence","label"),labels["origins"][i][3:],strict=True):
            require("image.origin."+key, label, string_value(field(key),"image."+key,coords), **coords)
        operand, children = operands[i]
        require("image.operand",operand,native_index(field("operand"),"image.operand",coords),**coords)
        require("map.origin.children",children,row["children"],**coords)
        for pos,child in enumerate(children or [0,0]):
            require("image.child-origin",child,native_index(field("child_"+str(pos)),"image.child",coords),
                    child_position=pos+1,**coords)
    require("image.constant-count",len(form["constants"]),len(tables["constants"]["rows"]))
    for i,(key,value) in enumerate(form["constants"]):
        fields=tables["constants"]["rows"][i]["fields"]
        for field,expected in (("key",key),("decimal",str(value))):
            token=span(source,fields[field],"image.constant",{"constant":i})
            require("image.constant."+field,expected,string_value(token,"image.constant",{"constant":i}),constant=i)
    fields=tables["image"]["fields"]
    for key,want in (("subject_sha256",form["subject"]),("profile",profile)):
        require("image."+key,want,string_value(span(source,fields[key],"image."+key,{}),"image."+key,{}))
    for key,want in (("definition_count",len(form["defs"])),("origin_count",len(origin_rows)),
                     ("constant_count",len(form["constants"])),("entry_origin",form["defs"][form["entry"]][2][0][1])):
        require("image."+key,want,native_index(span(source,fields[key],"image."+key,{}),"image."+key,{}))


def check_instructions(form, source, mapping):
    # Read the C in byte order. The map cannot grant permission to reorder the two child computations.
    pattern = rb"\b(m1_(?:local|literal|call|arguments))\(([^;\n]*)\);"
    map_rows = {(r["definition"],r["instruction"]):r for r in mapping["instructions"]}
    require("map.instruction-count",sum(len(d[2])+1 for d in form["defs"]),len(map_rows))
    for d,arity,body,exit_op in form["defs"]:
        function=mapping["definitions"][d]["range"]
        actual=list(re.finditer(pattern,span(source,function,"map.function.range",{"definition":d})))
        expected=[]
        for i,cmd in enumerate(body):
            if cmd[0]=="call":
                first=next(ix for ix,v in enumerate(body) if v[0] in ("local","literal") and v[1]==cmd[4][0])
                expected.insert(next(k for k,row in enumerate(expected) if row[0]==first),
                                (first,"arguments",cmd[2],cmd))
            if cmd[0]!="enter":
                expected.append((i,cmd[0],cmd[2],cmd))
        require("source.operation-count",len(expected),len(actual),definition=d)
        for (i,op,origin,cmd),match in zip(expected,actual,strict=True):
            record=map_rows[d,i]
            site=form["origins"][origin][1]
            coords=dict(definition=d,instruction=i,site=site,origin=origin)
            if form["origins"][origin][3]:
                coords["child_position"]=form["origins"][origin][3][-1][2]
            require("source.opcode","m1_"+op,match[1].decode(),**coords)
            args=match[2].split(b", ")
            require("source.frame-and-run",["flow->run","frame"],[a.decode() for a in args[:2]],**coords)
            require("source.origin",origin,native_index(args[2],"source.origin",coords),**coords)
            if op=="arguments":continue
            require("map.opcode",op,record["opcode"],**coords)
            require("map.instruction-origin",origin,record["origin"],**coords)
            beg,end=record["range"]["start"],record["range"]["end"]
            offset=function["start"]+match.start()
            require("map.instruction-range",True,beg<=offset and function["start"]+match.end()<=end,**coords)
            if op in ("local","literal"):
                key="slot" if op=="local" else "constant"
                require("source."+key,cmd[3],native_index(args[3],"source."+key,coords),**coords)
                require("map."+key,args[3].decode(),span(source,record["operands"][key],"map."+key,coords).decode(),**coords)
                require("source.destination","&cells->d"+str(d)+"_t"+str(cmd[1]),args[4].decode(),**coords)
            else:
                for position,temp in enumerate(cmd[4],1):
                    require("source.call.argument","&cells->d"+str(d)+"_t"+str(temp),args[position+2].decode(),
                            argument=position,**coords)
                callee=mapping["definitions"][cmd[3]]["symbol"]
                require("source.callee",callee,span(source,record["operands"]["callee"],"source.callee",coords).decode(),**coords)
                required_call = callee+"(flow, callee, cells, &cells->d"+str(d)+"_t"+str(cmd[1])+");"
                block = span(source,record["range"],"source.call.range",coords)
                require("source.callee-frame-and-result",1,block.count(required_call.encode()),**coords)
        r=map_rows[d,len(body)]
        return_source="&cells->d"+str(d)+"_t"+str(exit_op[1])
        require("source.return-move",1,span(source,r["range"],"source.return.range",{"definition":d}).count(
            ("printed_move(flow, frame, "+return_source+", out);").encode()),definition=d)
        require("source.return","&cells->d"+str(d)+"_t"+str(exit_op[1]),
                span(source,r["operands"]["source"],"source.return",{"definition":d}).decode(),definition=d)
    root=form["entry"];entry=map_rows[root,0];coords={"definition":root,"instruction":0,"origin":entry["origin"]}
    root_symbol=mapping["definitions"][root]["symbol"]
    enter=span(source,entry["range"],"source.entry-range",coords)
    require("source.root-call",1,enter.count((root_symbol+"(&flow, root, &cells, &cells.result);").encode()),**coords)
    expected_enter="m1_enter(flow.run, ((size_t)"+str(form["defs"][root][2][0][1])+"ULL), &root);"
    require("source.enter-frame",1,enter.count(expected_enter.encode()),**coords)
    require("source.entry",form["defs"][root][2][0][1],
            native_index(span(source,entry["operands"]["origin"],"source.entry",coords),"source.entry",coords),**coords)


def check_references(source, mapping, rows):
    types={"m1_run","m1_offer","m1_image","m1_value","m1_frame","m1_status","m1_definition","m1_origin","m1_natural_entry"}
    pattern=rb'"(?:\\.|[^"\\])*"|/\*.*?\*/|//[^\n]*|\b(m1_[A-Za-z_0-9]+)\b'
    checked={r["name"]:i for i,r in enumerate(rows)}
    found=[]
    for m in re.finditer(pattern,source,re.DOTALL):
        if m[1] is None:continue
        name=m[1].decode("ascii")
        if name in types:continue
        if name==mapping["entry_wrapper"]["symbol"] and m.start() in range(mapping["entry_wrapper"]["prototype_range"]["start"],
                                                                            mapping["entry_wrapper"]["prototype_range"]["end"]):
            continue
        if name not in checked:
            raise Refusal("source.runtime-capability",list(checked),name,byte=m.start())
        found.append((name,m.start(),m.end()))
    require("map.runtime-references",found,[(r["symbol"],r["range"]["start"],r["range"]["end"]) for r in mapping["references"]])
    # The emitted operations and shared lifecycle impose obligations. Permission alone does not.
    required = {"m1_open","m1_admit","m1_enter","m1_return_value","m1_leave","m1_release",
                "m1_project","m1_close","m1_diagnostic"}
    for instruction in mapping["instructions"]:
        if instruction["opcode"] in ("local","literal","call"):
            required.add("m1_"+instruction["opcode"])
        if instruction["opcode"]=="call":
            required.add("m1_arguments")
    observed = {name for name,_,_ in found}
    require("source.missing-required-operation", [], sorted(required - observed))
    for index, reference in enumerate(mapping["references"]):
        name = reference["symbol"]
        coordinates = {"reference": index, "symbol": name, **reference["context"]}
        token_start = reference["range"]["start"]
        left = source.rfind(b"\n", 0, token_start) + 1
        right = source.find(b"\n", token_start)
        # The emitter places each direct call in one complete statement on its own line.
        statement = reference["statement_range"]
        require("map.reference-statement", [left, right + 1],
                [statement["start"], statement["end"]], **coordinates)
        for operand, interval in reference["operands"].items():
            span(source, interval, "map.reference-operand", {**coordinates, "operand": operand})
            if not left <= interval["start"] < interval["end"] <= right + 1:
                raise Refusal("map.reference-operand", [left, right + 1],
                              [interval["start"], interval["end"]], operand=operand, **coordinates)
        reference["checked_row_index"] = checked[name]


def verify(checked, source, mapping):
    require("source.header", ['#include "m1_runtime.h"', '#include <limits.h>'],
            [line.decode() for line in source.splitlines() if line.lstrip().startswith(b"#include")])
    check_instructions(checked.form,source,mapping)
    check_image(checked.form,checked.labels,checked.profile,source,mapping)
    check_references(source,mapping,checked.rows)
