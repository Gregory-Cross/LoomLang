"""Independent finite unequal-suffix positive and malformed-tail controls."""
from hashlib import sha256
from pathlib import Path
import sys
from replay_cards import Machine, bool_val, parse, print_json, unpack_seq

SUFFIXES={
    "left-longer":((1,0,1),(1,)),
    "right-longer":((1,),(1,0,1)),
    "left-empty":((),(1,0,1)),
    "right-empty":((1,0,1),()),
}

def main():
    folder=Path(sys.argv[1])
    for name,(a,b) in SUFFIXES.items():
        n=max(len(a),len(b))
        padded_left=a+(0,)*(n-len(a))
        padded_right=b+(0,)*(n-len(b))
        result=[x^y for x,y in zip(padded_left,padded_right,strict=True)]
        raw,doc=parse(folder/f"{name}.json")
        model=Machine(doc,"branch")
        report=model.run()
        assert report["available"]==[0,0] and report["status"]=="returned"
        value=next(v for f,v,_,_ in model.snap if f=="xorrows")
        actual=[bool_val(model,v) for v in unpack_seq(model,value)]
        expect=(1<<len(result)) | sum(bit<<i for i,bit in enumerate(reversed(result)))
        assert actual==result and report["value"]==expect
        print(print_json(dict(control=name,sha256=sha256(raw).hexdigest(),rows=[a,b], result=actual,
                             value=expect,debit=report["debit"])),flush=True)
    raw,doc=parse(folder/"bad-left-tail-shape.json")
    model=Machine(doc,"branch")
    report=model.run()
    assert report["value"]!=9
    print(print_json(dict(control="bad-left-tail-shape",sha256=sha256(raw).hexdigest(),
                         result_status=report["status"],value=report["value"],
                         standing="private model result is not the required returned natural")),flush=True)


if __name__=="__main__":
    main()
