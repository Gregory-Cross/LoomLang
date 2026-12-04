"""Generate admission controls from the component's unit catalog.

Packed-field holes use the real fixed-width table provider. Object keys and
iterator operands are exercised at the same admission boundary as their owning
callers. Production callers and physical sources have additional integration
controls; bytes lost before JSON parses cannot have a parsed-record index.
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from frontier import GateError, frontier
from image import table_rows
from record_units import UNITS, VARIANTS, required_fields

CASES = ("valid extra", "invalid extra", "missing field", "short", "admitted difference",
         "earlier difference before short suffix", "exhausted")
NO_ITEM = object()


def base_item(label, spec, variant):
    if spec.kind == "map":
        item = dict.fromkeys(spec.fields, 1)
        if label in VARIANTS:
            key, choices = VARIANTS[label]
            item[key] = variant
            item.update(dict.fromkeys(required_fields(label,item),1))
            item[key] = variant
        return item
    if spec.kind == "columns":
        return tuple(bytes(sum(n for _,n in group)) for group in spec.layout)
    if spec.kind == "resource":
        return (0,variant=="directory",bytes(16),(),frozenset(),None)
    if spec.kind == "exception":
        return (4096,bytes(12))
    if spec.kind == "tuple":
        return tuple(range(len(spec.fields)))
    if label.endswith("lines") or "search" in label or label in ("map lines","production expanded linker command",
                                                               "production link trace","production map literals","fixture dependency paths"):
        return "expected"
    if label=="patch lines":return b"expected\n"
    return 1


def components(label,spec,variant,item):
    fields = required_fields(label,item) if spec.kind=="map" else spec.fields
    for i,key in enumerate(fields):
        yield key,i,None
    if spec.kind == "columns":
        groups=enumerate(spec.layout)
    elif spec.kind in ("resource","exception"):
        layout=spec.layout[1] if spec.kind=="resource" and variant=="leaf" else spec.layout[0]
        groups=[(spec.fields.index("record"),layout)]
    else:
        groups=[]
    for i, members in groups:
        offset=0
        for field,width in members:
            yield spec.fields[i]+"."+field,i,(offset,width)
            offset+=width


def changed(spec,item,key,slot,region,mode):
    if mode=="valid":return item
    if spec.kind=="map":
        if mode=="short":return NO_ITEM
        out=dict(item)
        if mode=="missing":del out[key]
        else:out[key]=None
        return out
    if spec.kind=="atom":
        if mode!="invalid":return NO_ITEM
        if isinstance(item,bytes):return b"other\n"
        return "other" if isinstance(item,str) else 2
    parts=list(item)
    if region:
        offset,width=region
        data=bytearray(parts[slot])
        if mode=="invalid":data[offset]^=1
        elif mode=="missing":del data[offset:offset+width]
        else:del data[offset+width-1:]
        parts[slot]=bytes(data)
    elif mode=="missing":
        del parts[slot]
    elif mode=="short":
        if isinstance(parts[slot],bytes):parts[slot]=parts[slot][:-1]
        else:return NO_ITEM
    elif isinstance(parts[slot],bytes):
        parts[slot]=bytes([parts[slot][0]^1])+parts[slot][1:]
    elif isinstance(parts[slot],bool):parts[slot]=not parts[slot]
    else:parts[slot]="contrast" if parts[slot]!="contrast" else None
    return tuple(parts)


def examine(label,spec,good,bad,missing,short,case):
    rows = {
        "valid extra": (good,good), "invalid extra": (good,bad),
        "missing field": (good,missing), "short": (good,short),
        "admitted difference": (good,bad), "earlier difference before short suffix": (bad,short),
        "exhausted": (good,),
    }[case]
    limit=2 if case=="admitted difference" else 1
    visits=[]
    def source():
        for i,row in enumerate(rows):
            visits.append(i)
            if row is NO_ITEM:raise GateError("INCOMPLETE","unavailable candidate field")
            yield row
    if spec.kind=="columns":
        widths=[sum(n for _,n in g) for g in spec.layout]
        # Source adapters return the selected column of a particular row.
        # A missing row/column or a physically short constituent is observable
        # before table_rows can offer that row to frontier.
        def column(j):
            def read(at,width):
                i=at//width
                visits.append(i)
                row=rows[i]
                if row is NO_ITEM or len(row)!=len(widths):raise GateError("INCOMPLETE","missing table column")
                return row[j]
            return read
        search=table_rows(len(rows),limit,label,[(column(i),0,w) for i,w in enumerate(widths)])
    else:
        search=frontier(source(),limit,label)
    try:
        for i,row in enumerate(search):
            if row!=good:
                raise GateError("MISMATCH","different admitted value",index=i)
    except GateError as exc:
        result=exc.record
    else:
        result={"status":"COMPLETE"}
    want={"valid extra":("CAPPED",1),"invalid extra":("CAPPED",1),"short":("INCOMPLETE",1),
          "missing field":("INCOMPLETE",1),"admitted difference":("MISMATCH",1),
          "earlier difference before short suffix":("MISMATCH",0),"exhausted":("COMPLETE",None)}[case]
    assert (result["status"],result.get("index"))==want,(label,case,result,want)
    assert set(visits)==({0} if case in ("exhausted","earlier difference before short suffix") else {0,1})
    return result


def run():
    groups=[]
    for label,spec in UNITS.items():
        variants=[None]
        if label in VARIANTS:
            selector,choices=VARIANTS[label]
            variants=[("target" if label=="production commands" else "compile"),*choices]
        if spec.kind=="resource":variants=["directory","leaf"]
        for variant in variants:
            good=base_item(label,spec,variant)
            for key,slot,region in components(label,spec,variant,good):
                contrasts=[changed(spec,good,key,slot,region,mode) for mode in ("invalid","missing","short")]
                result={case:examine(label,spec,good,*contrasts,case) for case in CASES}
                groups.append(dict(reader=label,variant=variant,field=key,cases=result))
    return groups


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    rows=run()
    with args.output.open("x",encoding="utf-8") as f:
        json.dump({"readers":len(UNITS),"groups":rows,"scenarios":CASES},f,indent=2)
    print(len(UNITS),"reader labels;",len(rows),"field/variant selections;",len(rows)*len(CASES),"outcomes")
