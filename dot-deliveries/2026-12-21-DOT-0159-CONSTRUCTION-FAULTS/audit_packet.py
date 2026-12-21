"""Read-only independent checks of published rows, not the author models."""
import collections as C
import hashlib
import itertools
import json
from pathlib import Path

packet=json.loads((Path(__file__).parent/'CUTS.json').read_bytes())
fixtures={f["subject"]:f for f in packet["fixtures"]}
rows={r['id']:r for r in packet['paths']}
assert len(rows)==990==len(packet['paths']) and len(fixtures)==18
actual=C.Counter()
proved_edges=C.Counter()
for f in fixtures.values():
    src=f["source"].encode("ascii")
    assert hashlib.sha256(src).hexdigest()==f["source_sha256"] and len(src)==f["source_bytes"]
    x,k=int(f["x"]),int(f["literal"])
    op=f["op"]
    target = x+k if op=="add" else x*k if op=="mul" else max(0,x-k)
    assert f["result"]==str(target)
    assert f["P"]==3 and f["C"]==3+sum(f["invoice"][c] for c in "ARTW")
    assert f["fresh_result"]==(target!=x and target!=k)
for r in rows.values():
    f=fixtures[r["subject"]]; p=r["public"]; i=r["internal"]; b=f["budgets"][r["budget_label"]]
    assert p["used"]+p["remaining"]==p["budget"]==b and 0<=p["used"]<=b
    assert i["nodes_initial"]==1+len({f["x"],f["literal"]})
    assert i["nodes_final"]-i["nodes_initial"]==i["content_delta"]
    assert i["content_delta"]==int(i["lookups"] and f["fresh_result"])
    assert i["lookups"]<=i["computations"]<=i["callback_entries"]<=i["quoted"]<=1
    assert p["started"] and len(i["transitions"])<=24 and i["nodes_final"]<=16
    if p["status"]=="tool_error":
        assert r["cut_reached"] and p["exit"]==4 and p["at"]["source_offset"] is None
        assert p["facts"]=={"phase":"evaluate"} and p["invoice"] is None and p["failed_debit"] is None and p["value"] is None
        assert p["used"]==(f["C"] if i["callback_entries"] else f["P"])
    if p["status"]=="out_of_fuel":
        assert p["exit"]==2 and p["facts"]["failed_operation_debit"]=="0"
        assert p["failed_debit"]==0 and p["value"] is None and not i["callback_entries"] and not i["lookups"]
        assert (p["at"]["expr_path"],p["used"])==([1],2) if b==2 else (p["at"]["expr_path"],p["used"])==([],3)
    if p["status"]=="returned":
        assert p["exit"]==0 and p["used"]==f["C"] and p["value"]["nodes"][0]["decimal"]==f["result"]
        assert r["injection"] is None and i["lookups"]==1
    actual[p["status"]]+=1
assert actual=={"returned":36,"out_of_fuel":450,"tool_error":504}
for field,group in [('public','public_equivalence_classes'),('internal','model_state_classes')]:
    counts=C.Counter()
    for index,classes in packet[group].items():
        signatures=set()
        for cls in classes:
            for n in cls:
                counts[n]+=1
                assert n.startswith(index+'/') and rows[n][field]==rows[cls[0]][field]
            signature=json.dumps(rows[cls[0]][field],sort_keys=True)
            assert signature not in signatures
            signatures.add(signature)
    assert counts==C.Counter({n:1 for n in rows})
for e in packet["adjacent_cut_comparisons"]:
    a,z=rows[e["earlier"]],rows[e["later"]]
    assert (a["public"]==z["public"])==e["public_equal"]
    proved_edges[e["public_equal"]]+=1
assert proved_edges=={True:576,False:144}
print("990 rows, both equivalence partitions and 720 adjacent cuts independently checked.")
