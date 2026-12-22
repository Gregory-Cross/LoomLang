"""Independently bind and replay the selected (readable, minified) A3b t=8 start.

No imports from the author packet. Document hash/byte checks are separate
from the modeled settlement and the exhaustive tiny matrix checks.
"""
import argparse
import hashlib
import pathlib
from replay_cards import parse, print_json, run_doc
from transport_size import blob, inverse, remapped

CEILING = 16_300


def alpha_maps(old,new):
    """Infer bijections in written order, then require exact inverse renaming."""
    p,q = old["program"]["definitions"],new["program"]["definitions"]
    df = dict(zip(p,q,strict=True))
    sf = {d:dict(zip(p[d]["sites"],q[n]["sites"],strict=True)) for d,n in df.items()}
    pf = {d:dict(zip(p[d]["parameters"],q[n]["parameters"],strict=True)) for d,n in df.items()}
    cf = dict(zip(old["declarations"],new["declarations"],strict=True))
    pool = dict(zip(old["pool"],new["pool"],strict=True))
    if any(len(set(m.values()))!=len(m) for m in [df,cf,pool,*sf.values(),*pf.values()]):
        raise ValueError("label mapping not one-to-one")
    return df,sf,pf,cf,pool


def qualification(readable,compact,profile):
    a,x = parse(readable)
    b,y = parse(compact)
    seal = hashlib.sha256(pathlib.Path(profile).read_bytes()).hexdigest()
    for doc in (x,y):
        assert doc["context"]["descriptors"]["hash"] == seal
    assert len(b) <= CEILING, (len(b),CEILING)
    expect = blob(y)
    assert b in (expect,expect+b"\n")
    matches = x==y
    if matches:
        assert blob(x)==blob(y)
    else:
        m = alpha_maps(x,y)
        assert blob(remapped(x,m))==blob(y)
        assert blob(remapped(y,inverse(m)))==blob(x)
    return dict(readable_bytes=len(a),compact_bytes=len(b),ceiling_bytes=CEILING,
                headroom_bytes=CEILING-len(b),transport_hex_chars=2*len(b),
                parsed_equality=matches,reversible_alpha_matches=not matches,
                same_parsed_member_order=matches,profile_sha256=seal,
                readable_sha256=hashlib.sha256(a).hexdigest(),compact_sha256=hashlib.sha256(b).hexdigest())


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("readable")
    ap.add_argument("compact")
    ap.add_argument("profile")
    ap.add_argument("--bound-shorts",type=pathlib.Path,
                    help="check exact published allowance-cut documents before replay")
    ap.add_argument("--bind-only",action="store_true")
    args=ap.parse_args()
    result=qualification(args.readable,args.compact,args.profile)
    print(print_json({"behavior":"TRANSPORT",**result}),flush=True)
    if args.bound_shorts is not None:
        _,base=parse(args.compact)
        for axis in ("W","C"):
            subject=args.bound_shorts/f"H8-{axis}-short.json"
            raw,doc=parse(subject)
            grant=base["grant"] | {axis:base["grant"][axis]-1}
            assert blob(base | {"grant":grant})==blob(doc)
            print(print_json({"behavior":"SHORT-BOUND","axis":axis,
                             "sha256":hashlib.sha256(raw).hexdigest(),"grant":grant}),flush=True)
    if args.bind_only:
        assert args.bound_shorts is not None
        return
    rows=list(run_doc(args.compact,"branch","both",64,True,False))
    assert [r["variant"] for r in rows]==["exact","work-1","construction-1"]
    assert rows[0]["t"]==8 and rows[0]["table"]["status"]=="matched"
    assert rows[0]["value"]==8 and rows[0]["available"]==[0,0]
    assert rows[0]["first_cut"] is None
    assert rows[1]["t"]==rows[2]["t"]==8
    for r,axis in zip(rows[1:],[0,1],strict=True):
        assert r["value"] is None
        assert r["status"]=="allowance-stop"
        assert sum(r["grant"])==sum(rows[0]["grant"])-1
        assert r["grant"][axis]==rows[0]["grant"][axis]-1
        assert r["grant"][1-axis]==rows[0]["grant"][1-axis]
        assert r["first_cut"]["prefix"]==r["paid"]
        assert r["first_cut"]["before"]==r["available"]
        assert sum(r["available"])==sum(r["grant"])-sum(r["debit"])
        assert r["sample"]["prefix"]<=r["paid"]
    for r in rows:
        print(print_json(r))


if __name__=="__main__":
    main()
