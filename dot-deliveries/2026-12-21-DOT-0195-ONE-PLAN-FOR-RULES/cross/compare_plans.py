"""Fresh frozen separators against the three newly written matcher plans."""
import json
from pathlib import Path
from compare_author import (HERE, authors_reads, authors_refusals, independent_reads,
                            independent_refusals, repr_internal)
from ordered import catalogue_value
from plans import PLANS
from reference import linear


def structured(pool, ref):
    q = pool[ref]
    if type(q) is int:
        return ("natural", q)
    if q[0] == "tuple":
        return ("tuple", tuple(structured(pool, x) for x in q[1]))
    return ("case", *q[1:4], structured(pool, q[4]))


def main():
    found = {}
    source = json.loads((HERE/"SEPARATORS.json").read_text())
    for name,row in source.items():
        pool,heads,counts = row["pool"],row["heads"],row["counts"]
        args = [structured(pool, x) for x in row["args"]]
        oracle = row["expectation"]
        direct = linear(heads,args,counts)
        found[name] = {}
        for mode,plan in PLANS.items():
            result = plan(heads,args,counts)
            assert result["rule"] == oracle["first_rule"]
            assert [x["rule"] for x in result["attempts"]] == oracle["attempted"]
            assert {k: repr_internal(v) for k,v in result["bindings"].items()} == {
                k: catalogue_value(pool,ref) for k,ref in oracle["bindings"]}
            assert authors_refusals(result["attempts"]) == independent_refusals(oracle["rejected"],pool)
            common, extra = authors_reads(result["accesses"])
            base = independent_reads(oracle["inspections"],pool)
            cell = {
                "shared-vocabulary-order-equal": common == base,
                "whole-author-physical-model-equal": result["accesses"] == direct["accesses"],
                "shared-vocabulary-reads": len(common),
                "extra-nullary-shape-reads": len(extra),
            }
            found[name][mode] = cell
    for x in found.values():
        assert x["ordered-bytecode"]["shared-vocabulary-order-equal"]
        assert x["ordered-bytecode"]["whole-author-physical-model-equal"]
    assert not found["repeated-tag"]["lazy-tag"]["whole-author-physical-model-equal"]
    assert found["repeated-tag"]["lazy-tag"]["shared-vocabulary-reads"] == 3
    assert found["dead-later-row"]["once-tree"]["shared-vocabulary-reads"] == 2
    assert found["live-later-row-unreached"]["once-tree"]["shared-vocabulary-reads"] == 4
    assert found["fail-left-no-read-right"]["once-tree"]["shared-vocabulary-reads"] == 3
    print(json.dumps(found, sort_keys=True))


if __name__ == "__main__":
    main()
