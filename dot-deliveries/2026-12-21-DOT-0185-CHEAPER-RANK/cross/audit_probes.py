"""Independent replay of the authored finite, exact row fault documents."""
import argparse
import hashlib
from pathlib import Path
from replay_cards import Machine, bool_val, parse, print_json, unpack_seq


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("folder",type=Path)
    ap.add_argument("--group",type=int,default=2)
    a=ap.parse_args()
    assert a.group in (2,4,8,16,32)
    left=[1]+[0]*(a.group-1)+[1]
    right=[1,1]+[0]*(a.group-1)
    healthy=[x^y for x,y in zip(left,right,strict=True)]
    cases={"correct":healthy, "drop-final-group":healthy[:-1],
           "repeat-final-group":healthy+healthy[-1:],
           "wrong-truth":[1]+healthy[1:]}
    assert len({tuple(v) for v in cases.values()})==4
    for title,want in cases.items():
        p=a.folder/f"{title}.json"
        raw,doc=parse(p)
        m=Machine(doc,"branch")
        row=m.run()
        assert row["status"]=="returned" and row["available"]==[0,0]
        got_called={name:v for name,v,_,_ in m.snap}
        actual=[bool_val(m,v) for v in unpack_seq(m,got_called["xorrows"])]
        assert actual==want,(title,actual,want)
        value=(1 << len(want)) | sum(bit << i for i,bit in enumerate(reversed(want)))
        assert row["value"]==value == m.v.external(got_called["encodebits"])
        print(print_json(dict(control=title,group=a.group,sha256=hashlib.sha256(raw).hexdigest(),
                             row=actual,right=right,left=left,encoded=value,debit=row["debit"],
                             paid=row["paid"],frames=row["max_open_frames"],sample=row["sample"])),
              flush=True)


if __name__=="__main__":
    main()
