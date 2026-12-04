"""Prefix/suffix laws for every catalog field and command variant."""
import json
import sys
from pathlib import Path
from unit_controls import (UNITS, VARIANTS, GateError, NO_ITEM, base_item, changed, components, frontier, table_rows)

def first(label, spec, good, prefix, suffix, limit):
    seen = []
    seq = (*prefix, *suffix)
    def source():
        for i, item in enumerate(seq):
            seen.append(i)
            if item is NO_ITEM:
                raise GateError("INCOMPLETE","unavailable candidate field")
            yield item
    if spec.kind == "columns":
        widths = [sum(w for _, w in group) for group in spec.layout]
        def column(j):
            def read(at, width):
                i = at//width
                seen.append(i)
                if seq[i] is NO_ITEM or len(seq[i]) != len(widths):
                    raise GateError("INCOMPLETE", "missing table column")
                return seq[i][j]
            return read
        stream = table_rows(len(seq), limit, label, [(column(i),0,w) for i,w in enumerate(widths)])
    else:
        stream = frontier(source(), limit, label)
    try:
        for index, row in enumerate(stream):
            if row != good:
                raise GateError("MISMATCH", "different admitted value", index=index)
    except GateError as exc:
        return exc.record, seen
    raise AssertionError("expected a determined refusal")

def run():
    result = []
    for label, spec in UNITS.items():
        variants = [None]
        if label in VARIANTS:
            variants = ["target" if label=="production commands" else "compile", *VARIANTS[label][1]]
        elif spec.kind=="resource":
            variants = ["directory","leaf"]
        for variant in variants:
            good = base_item(label,spec,variant)
            for field, slot, region in components(label,spec,variant,good):
                bad, missing, short = (changed(spec,good,field,slot,region,mode) for mode in ("invalid","missing","short"))
                for reason, prefix, limit, status in (("admitted bad value",(bad,),2,"MISMATCH"),
                        ("missing component",(missing,),2,"INCOMPLETE"),("physical short",(short,),2,"INCOMPLETE"),
                        ("first over budget",(good,good),1,"CAPPED")):
                    reference, visits = first(label,spec,good,prefix,(),limit)
                    assert reference["status"]==status,(label,field,reference)
                    for name, suffix in (("valid",(good,)),("invalid",(bad,)),("missing",(missing,)),
                                         ("beyond allowance",tuple(good for _ in range(limit+1)))):
                        observed, requests = first(label,spec,good,prefix,suffix,limit)
                        assert observed==reference and requests==visits,(label,field,name,observed,reference)
                    result.append(dict(reader=label,variant=variant,field=field,prefix=reason,limit=limit,first=reference,
                                       suffixes=["valid","invalid","missing","beyond allowance"],requests=sorted(set(visits))))
    return result
if __name__=="__main__":
    result=run()
    Path(sys.argv[1]).write_text(json.dumps(result,indent=1),encoding="utf-8")
    print(len(result),"determined field prefixes;",len(result)*4,"suffix pairs")
