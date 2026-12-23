"""Small defensive checker for hand-authored, ordinary E3 record examples.
It reports first discrepancy. It does not reason about program validity, prices,
semantic values, identity correspondence, or installed runtime completeness.
"""
import json,sys
from pathlib import Path
from layout import D

def fail(path,why): raise ValueError(path+": "+why)
def typecheck(value,schema,path):
    if "$ref" in schema: return typecheck(value,D[schema["$ref"].split("/")[-1]],path)
    if "oneOf" in schema:
        matches=0
        for arm in schema["oneOf"]:
            try: typecheck(value,arm,path)
            except ValueError: continue
            matches+=1
        if matches!=1: fail(path,"not exactly one allowed layout")
    if "enum" in schema and value not in schema["enum"]: fail(path,"enumeration")
    if "const" in schema and value!=schema["const"]: fail(path,"literal")
    typ=schema.get("type")
    if typ=="object":
        if type(value) is not dict: fail(path,"expected object")
        keys=set(value)
        missing=set(schema.get("required",()))-keys
        if missing: fail(path,"missing "+min(missing))
        extra=keys-set(schema.get("properties",{}))
        if schema.get("additionalProperties") is False and extra: fail(path,"unexpected "+min(extra))
        for k,v in value.items():
            if k in schema.get("properties",{}): typecheck(v,schema["properties"][k],path+"."+k)
    elif typ=="array":
        if type(value) is not list: fail(path,"expected array")
        if not schema.get("minItems",0)<=len(value)<=schema.get("maxItems",len(value)): fail(path,"array length")
        for i,arm in enumerate(schema.get("prefixItems",[])): typecheck(value[i],arm,path+f"[{i}]")
        if "items" in schema:
            for i,item in enumerate(value): typecheck(item,schema["items"],path+f"[{i}]")
    elif typ=="integer":
        if type(value) is not int or value<schema.get("minimum",0): fail(path,"expected natural")
    elif typ=="string" and type(value) is not str: fail(path,"expected string")
    elif typ=="boolean" and type(value) is not bool: fail(path,"expected boolean")
    elif typ=="null" and value is not None: fail(path,"expected null")

def shape(v,name,path): typecheck(v,D[name],path)
def canon(v):
    return (json.dumps(v,ensure_ascii=False,separators=(",",":"),sort_keys=True)+"\n").encode("utf-8")
def pairs(seq):
    result={}
    for k,v in seq:
        if k in result: fail("$","duplicate member "+k)
        result[k]=v
    return result
def strings(v,path="$"):
    if type(v) is str and any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF for c in v): fail(path,"outside benign admitted string subset")
    if type(v) is list:
        for i,item in enumerate(v): strings(item,path+f"[{i}]")
    if type(v) is dict:
        for k,item in v.items():
            strings(k,path); strings(item,path+"."+k)
    if type(v) not in (int,bool,str,dict,list,type(None)): fail(path,"outside admitted scalar kinds")
    if type(v) is int and v<0: fail(path,"negative natural")

def record(r):
    if type(r) is not dict: fail("$","record object")
    kind=r.get("kind")
    if kind=="pre-entry":
        shape(r,"pre_entry","$")
        shape(r["report"],"located_report","$.report")
    elif kind=="public-projection":
        shape(r,"projection","$")
        p=r["projection"]; shape(p,"public_result","$.projection")
        outs=set(p)&{"result","stop","failure"}
        if len(outs)!=1: fail("$.projection","one end disposition")
        samples=set(p)&{"available","selected_debit"}
        if samples!=({"available","selected_debit"} if r["observer"]=="linked-exact" else set()): fail("$.projection","wrong observer sample presence")
        if "stop" in p and r["private_projection_accesses"]: fail("$.private_projection_accesses","no interrupted/refusal result access")
        for i,a in enumerate(r["private_projection_accesses"]): shape(a,"projection_access",f"$.private_projection_accesses[{i}]")
    elif kind=="private-event":
        shape(r,"event","$")
        t=r["terminal"]; shape(t,"terminal","$.terminal")
        if not t: fail("$.terminal","empty terminal")
        paid="commit" in t
        if paid!=r["debit_attempted"] or paid!=(r["attempted_debit"] is not None): fail("$.attempted_debit","commit presence")
        if r["committed_prefix_after"]!=r["committed_prefix_before"]+int(paid): fail("$.committed_prefix_after","ordinal increment")
        if "stop" in t: shape(t["stop"],"host_stop" if "cause" in t["stop"] else "cut","$.terminal.stop")
        fs=r["fragments"]; phases=[f.get("phase") for f in fs]
        before=r["requested"] is None
        if before:
            if phases or r["deficits"] is not None or paid or r["phase"]!="HostStop": fail("$.fragments","before-quote form")
        else:
            if not phases or phases[0]!="Quote": fail("$.fragments","starts with Quote")
            if paid and phases[-1]!="Commit": fail("$.fragments","paid line ends Commit")
            if not paid and "Commit" in phases: fail("$.fragments","unpaid line has no Commit")
        for i,f in enumerate(fs):
            ph=f.get("phase"); path=f"$.fragments[{i}]"
            name={"WorkCheck":"work_check","PairCheck":"pair_check","WorkHold":"hold","FullHold":"hold","Hold":"hold","SizePass":"size_pass","ConstructionCheck":"construction_check","Release":"release","HostStop":"host_fragment","Commit":"commit","PositionCheck":"position_check"}.get(ph)
            if name: shape(f,name,path)
            elif ph=="Quote":
                # Open nested Quote row vocabulary: insist only the two common fields.
                if "requested" not in f: fail(path,"missing requested")
                shape(f["requested"],"nullable_pair",path+".requested")
            elif ph!="Stage": fail(path,"unknown phase within bounded checker")
    elif kind=="private-structure":
        name={"let-extension":"let_extension","analysis-enter":"analysis_enter","analysis-select":"analysis_select","analysis-subject-cut":"analysis_cut"}.get(r.get("transition"))
        if name is None: fail("$","unsupported transition in desk checker")
        shape(r,name,"$")
    else: fail("$","unsupported kind")

def check(data):
    if not data: return "line 1: empty stream (no disposition established)"
    context=None; terminal=False; opens=[]
    for index,raw in enumerate(data.splitlines(keepends=True),1):
        try:
            if terminal: fail("$","line after end disposition")
            if not raw.endswith(b"\n"): fail("$","missing terminal LF")
            r=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs)
            strings(r)
            if canon(r)!=raw: fail("$","noncanonical byte order or spelling")
            record(r)
            key=(r["batch"],r["start"],r["observer"])
            if context is None: context=key
            if key!=context: fail("$","different purchase identity")
            tr=r.get("transition")
            if tr=="analysis-enter": opens.append((r["site"],r["visit"],r["activation"]))
            if tr in ("analysis-select","analysis-subject-cut"):
                if not opens or opens.pop()!=(r["site"],r["visit"],r["activation"]): fail("$","subject order")
            if r["kind"]=="pre-entry" and index!=1: fail("$","pre-entry must be alone")
            if r["kind"] in ("pre-entry","public-projection"):
                if opens: fail("$","unclosed subject")
                terminal=True
        except (ValueError,TypeError,KeyError,UnicodeError) as exc:
            return f"line {index}: {exc}"
    if not terminal: return f"line {index+1}: no terminal disposition (incomplete)"
    return "OK (bounded desk layout only)"
def compare(left,right):
    """Only compare two complete streams from the stated ordinary subset."""
    for name,data in (("left",left),("right",right)):
        verdict=check(data)
        if not verdict.startswith("OK"): return name+" "+verdict
    aa=left.splitlines(keepends=True); bb=right.splitlines(keepends=True)
    for i,(a,b) in enumerate(zip(aa,bb),1):
        if a!=b:
            pos=next((j for j,(x,y) in enumerate(zip(a,b),1) if x!=y),min(len(a),len(b))+1)
            return f"line {i}, byte {pos}: canonical records differ"
    if len(aa)!=len(bb): return f"line {min(len(aa),len(bb))+1}: stream lengths differ"
    return "OK (complete bounded desk records byte-identical)"
if __name__=="__main__":
    left=Path(sys.argv[1]).read_bytes()
    result=check(left) if len(sys.argv)==2 else compare(left,Path(sys.argv[2]).read_bytes())
    print(result)
    sys.exit(0 if result.startswith("OK") else 1)
