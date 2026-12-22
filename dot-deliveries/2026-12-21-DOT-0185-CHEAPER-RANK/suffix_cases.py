"""Paper checks for both orders of unequal and omitted residual suffixes."""
from hashlib import sha256
import json
from pathlib import Path
import paper_meter as M
from probe_groups import dd_probe
from fixture import encode

CASES=(
    ("left-longer",((1,0,1),(1,)),9),
    ("right-longer",((1,),(1,0,1)),9),
    ("left-empty",((),(1,0,1)),13),
    ("right-empty",((1,0,1),()),13),
)

def main():
    q=Path("suffix-fixtures");q.mkdir(exist_ok=True)
    out=[]
    for name,rows,want in CASES:
        d=dd_probe(name,rows=rows)
        r=M.evaluate(d)
        assert (r["status"],r["answer"])==("returned",want),(name,r["status"],r["answer"])
        d=dd_probe(name,grant=r["debit"],rows=rows)
        r=M.evaluate(d)
        assert r["available"]=={"W":0,"C":0} and r["answer"]==want
        path=q/f"{name}.json"
        b=encode(d).encode()
        path.write_bytes(b)
        out.append(dict(name=name,rows=rows,actual=r["answer"],expected=want,
                        debit=r["debit"],document=str(path),sha256=sha256(b).hexdigest()))
    d=dd_probe("bad-left-tail-shape",rows=CASES[0][1])
    try:
        r=M.evaluate(d)
    except M.BadDocument as e:
        assert "natural result" in str(e)
        bad={"status":"refused by desk model","diagnostic":str(e)}
    else:
        assert r["status"]!="returned" or r["answer"]!=CASES[0][2]
        bad={"status":r["status"],"unexpected_result":r["answer"]}
    path=q/"bad-left-tail-shape.json"
    b=encode(d).encode()
    path.write_bytes(b)
    out.append(dict(name="bad-left-tail-shape",document=str(path),sha256=sha256(b).hexdigest(),
                    expected=CASES[0][2],**bad))
    Path("SUFFIX-CHECKS.json").write_text(json.dumps(out,indent=2)+"\n")
    print(out)

if __name__=="__main__":main()
