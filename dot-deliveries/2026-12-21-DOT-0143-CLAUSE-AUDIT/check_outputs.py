#!/usr/bin/env python3
"""Second author check: parse the catalog directly and verify returned bytes with bit masks."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import itertools
import json
from pathlib import Path
import resource


def reject_duplicate_items(items):
    keys = tuple(k for k,_ in items)
    if len(keys) != len(set(keys)):
        raise ValueError("nonunique JSON object")
    return dict(items)


def decode(data):
    return json.loads(data, object_pairs_hook=reject_duplicate_items)


def read(path, cap):
    with path.open("rb") as f:
        blob=f.read(cap+1)
    if len(blob) > cap:
        raise ValueError("CAPPED byte read")
    return blob


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public-bytes",type=Path,required=True)
    parser.add_argument("--delivery",type=Path,required=True)
    a=parser.parse_args()
    resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
    print("BEGIN_BITMASK", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    catalog=decode(read(a.public_bytes/"compiler/fixtures/conformance/claims.json",1<<18))
    raw=read(a.public_bytes/"compiler/fixtures/conformance/cases.jsonl",1<<18)
    matrix=decode(read(a.delivery/"MATRIX.json",1<<20))
    losses=decode(read(a.delivery/"LOSSES.json",1<<20))
    sheet={r["id"]:(i,r["expected"]) for i, r in enumerate(map(decode,raw.splitlines()),1)}
    names=sorted(catalog["case_clauses"])
    assert len(sheet)==len(raw.splitlines())==12
    assert len(names)==90
    bit={x:2**i for i,x in enumerate(names)}
    owner={}
    cmask={}
    for c,e in catalog["claims"].items():
        bm=0
        for n in e["cases"]:
            assert n not in owner
            owner[n]=c
            bm |= bit[n]
        assert bm
        cmask[c]=bm
    assert set(owner)==set(names)
    fmask,rmask={},{}
    inverse={}
    for name,r in catalog["case_clauses"].items():
        p=matrix["case_forward"][name]
        assert p["owner"]==[owner[name]]
        assert p["fixture_line"] == (sheet[name][0] if name in sheet else None)
        if name in sheet:
            assert matrix["local_cases"][name]["expected"]==sheet[name][1]
        for ns,mask in (("forms",fmask),("rules",rmask)):
            assert r[ns].keys()==p[ns].keys()
            for label,sentence in r[ns].items():
                q=p[ns][label]
                assert q["sentence"]==sentence
                assert q["catalog_line"]>0
                mask[label]=mask.get(label,0)|bit[name]
                inverse.setdefault((ns[:-1],label),{})[name]=(sentence,q["catalog_line"])
    visited_edges=sum(len(items) for items in inverse.values())
    assert visited_edges <= 5000
    assert visited_edges == 373
    assert tuple(map(len,(fmask,rmask,catalog["documentary"]))) == (14,36,5)
    assert rmasks_docs(rmask,catalog)
    assert {k:len(v) for k,v in matrix["clause_inverse"].items()}=={"rule":36,"form":14}
    for (ns,clause),items in inverse.items():
        out=matrix["clause_inverse"][ns][clause]
        assert len(out)==len(items)
        assert {e["case"]:(e["sentence"],e["catalog_line"]) for e in out}==items
    rosters={}
    target_bits={}
    target_clauses={}
    exceptions=[]
    for ctl,roster in catalog["controls"].items():
        assert len(roster)==len(set(roster))
        rosters[ctl]=sum(bit[n] for n in roster)
        t=catalog["control_targets"][ctl]
        assert matrix["controls"][ctl]["target"]==t
        assert matrix["controls"][ctl]["roster"]==roster
        if "boundary" in t:
            assert t["boundary"]=="roster" and list(sorted(t))==["boundary","field"]
            exceptions.append(ctl)
            continue
        n,k=t["case"],t["clause"]
        assert n in roster
        target_bits[ctl]=bit[n]
        namespaces=[ns for ns in ("rule","form") if n in inverse.get((ns,k),())]
        assert len(namespaces)==1
        target_clauses[ctl]=(rmask if namespaces[0]=="rule" else fmask)[k]
        alts=losses["named_target_alternatives"][ctl]
        assert alts["alternatives_catalog"]==sorted(x for x in names if x!=n and target_clauses[ctl]&bit[x])
        assert alts["alternatives_in_roster"]==sorted(x for x in roster if x!=n and target_clauses[ctl]&bit[x])
    assert len(exceptions)==3 and len(rosters)==19 and len(target_bits)==16
    table=losses["scenarios"]
    assert len(table)==4095
    distribution=Counter()
    expected_places=itertools.chain.from_iterable(itertools.combinations(names,s) for s in (1,2))
    for actual, ds in zip(table,expected_places,strict=True):
        remain=~sum(bit[n] for n in ds)
        emptied = lambda bitmap: sorted(k for k,m in bitmap.items() if m and not (m & remain))
        named=emptied(target_bits)
        changed=sorted(r for r,m in rosters.items() if m != m&remain)
        want=[list(ds),emptied(rmask),emptied(fmask),emptied(cmask),named,
              [k for k in named if not (target_clauses[k]&remain)],
              [k for k in named if not (target_clauses[k]&rosters[k]&remain)],
              changed,emptied(rosters),[k for k in changed if k in exceptions]]
        assert actual==want,(ds,actual,want)
        distribution[len(ds)]+=1
    assert distribution == {1:90,2:4005}
    minima={1:{},2:{}}
    for label,mask in itertools.chain(((("rule",k),v) for k,v in rmask.items()),
                                      ((("form",k),v) for k,v in fmask.items()),
                                      ((("claim",k),v) for k,v in cmask.items()),
                                      ((("target",k),v) for k,v in target_bits.items())):
        degree=mask.bit_count()
        if degree <= 2:
            cuts=tuple(n for n in names if mask&bit[n])
            minima[degree].setdefault(cuts,set()).add(label)
    for degree,out in minima.items():
        got={tuple(r["cases"]):set(map(tuple,r["lost"])) for r in losses["minimal_losses_by_support"][str(degree)]}
        assert got==out
    print("BITMASK_OK",f"{len(owner)} ownerships, {visited_edges} edges both directions, {len(sheet)} payload joins, "
          f"{len(rosters)} controls, {len(minima[1])} singleton minima and {len(minima[2])} pair minima, "
          f"{distribution[1]} singles + {distribution[2]} unordered pairs")
    print("PEAK_RSS_KIB",resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    print("END_BITMASK",datetime.now(timezone.utc).isoformat(timespec="seconds"))


def rmasks_docs(rmask,catalog):
    return set(catalog["rules"]) == rmask.keys() | catalog["documentary"].keys() and rmask.keys().isdisjoint(catalog["documentary"])


if __name__=="__main__":
    main()
