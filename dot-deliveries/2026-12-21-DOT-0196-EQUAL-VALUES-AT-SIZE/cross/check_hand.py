"""Compare sealed hand derivations with new linear oracle and two named byte slices."""
import json
from pathlib import Path
import sys

from full_content import Oracle, read_offer, write_json

ROOT = Path(__file__).resolve().parent


def events(x,key):
    return [e[key] for e in x["events"]]


def getcase(lookup,name,time=False):
    k=lookup[name]
    return [(r["commit"]["name"],r["commit"]["interned"],
             *([r["commit"]["live_before"]] if time else [])) for r in k["formations"]]


def wire(obj):
    # Strict UTF-8 scalar strings, decimal naturals, lexicographic key order and LF.
    # All compared records are within the named two E3 examples.
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n"


def check(src, output=None):
    xs={}
    for p in sorted((ROOT/"offers").glob("*.json")):
        d=read_offer(p)
        xs[d["start"]]=Oracle(d).run()
    assert len(xs)==6
    h1=xs["H1-post-last-holder"]
    assert events(h1,"site")==["d.entry","d.a","d.t1","d.v","d.b","d.t2"]
    assert events(h1,"available_after")==[[9,4],[8,4],[5,2],[4,2],[3,2],[0,0]]
    assert h1["paid"]==[10,4] and h1["logical_live_peak_including_pins"]==4
    assert getcase(xs,"H1-post-last-holder",True)==[(["formed",1],False,False),(["formed",1],True,False)]
    assert h1["terminal"]=={"value":{"tuple":[{"nat":1}]},"value_name":["formed",1]}
    assert h1["linked"]==[[3,2],[0,0]]

    h2=xs["H2-case-distinction"]
    assert events(h2,"available_after")==[[19,10],[18,10],[15,8],[14,8],[11,6],[10,6],[7,4],[0,0]]
    assert getcase(xs,h2["start"])==[(["pool","z"],True),(["formed",1],False),(["formed",2],False),(["formed",3],False)]
    assert [x["commit"]["child_names"] for x in h2["formations"]]==[
        [["pool","e"]],[["pool","u"]],[["pool","e"]],[["pool","z"],["formed",1],["formed",2]]]
    assert h2["logical_live_peak_including_pins"]==6 and h2["linked"]==[[7,4],[0,0]]

    h3a=xs["H3a-seeded-zero"]
    h3b=xs["H3b-unseeded-zero"]
    for r in [h3a,h3b]:
        assert events(r,"available_after")==[[7,3],[6,3],[4,2],[3,2],[0,0]]
        assert r["linked"]==[[2,1],[4,2]] and r["logical_live_peak_including_pins"]==5
        assert r["terminal"]["value"]=={"tuple":[{"nat":1}]}
    assert getcase(xs,h3a["start"])==[(["canonical","natural-zero"],True),(["formed",1],False)]
    assert getcase(xs,h3b["start"])==[(["formed",1],False),(["formed",2],False)]

    required={"H4-hold-stop":([2,0],2,[[0,0],[3,2]],0,["stop"]),
              "H5-commit-stop":([5,2],3,[[3,2],[0,0]],1,["commit","stop"])}
    for k,(paid,num,linked,misses,keys) in required.items():
        r=xs[k]
        assert (r["paid"],r["commits"],r["linked"],r["misses"])==(paid,num,linked,misses)
        assert sorted(r["events"][-1]["terminal"])==keys
        assert r["terminal"]["cause"]=="timer"
    assert xs["H4-hold-stop"]["events"][-1]["released_full_hold"]==[[3,2]]
    assert xs["H5-commit-stop"]["events"][-1]["released_full_hold"]==[]
    raw=Path(src,"compiler/m2/editions/E3/byte-cases.json").read_bytes()
    assert len(raw)<100_000
    named=json.loads(raw)
    for row in named["interruptions"]:
        offer=row["offer"]
        if offer["start"] not in {"Stop11","Stop12"}:
            continue
        r=Oracle(offer).run()
        terminal=r["events"][-1]
        assert r["terminal"]==row["terminal_stop"]
        assert sorted(terminal["terminal"])==sorted(row["terminal_keys"])
        assert terminal["released_full_hold"]==row["full_hold_released"]
        assert row["rule_selection_lines"]==0
        line=wire({"kind":"public-projection","batch":offer["batch"],"start":offer["start"],
                   "observer":row["observer"],"private_projection_accesses":[],
                   "projection":{"public_actions":[],"later_readable_state":{},
                                 "stop":{"cause":r["terminal"]["cause"]},"selected_debit":r["linked"][0],
                                 "available":r["linked"][1]}})
        assert line.encode()==row["expected_projection_line"].encode()
    if output:
        Path(output).write_text(write_json(xs),encoding="utf-8")
    print("6/6 independent private logical hand starts pass (5 hand scenario groups, seeded pair counted twice).")
    print("2/2 named Stop11/12 exact terminal slices and complete linked projection bytes; full private/native record not tested.")


if __name__=="__main__":
    check(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)
