"""Checking the tutorial's highlighted arithmetic against normalized model output only."""
import json
from pathlib import Path
from itertools import product

ROOT=Path(__file__).resolve().parent
def load(i,kind):
    p=ROOT/kind/(f"{i:02d}.normalized.json" if kind=="records" else f"{i:02d}.candidate.json")
    return json.loads(p.read_text())

# Direct written expectations, not imported from model.py.
samples=[([1,0],[998,100]),([29,3],[968,97]),([29,3],[938,95]),
         ([12,4],[984,96]),([4,0],[993,100]),([25,2],[972,98]),
         ([25,2],[972,98]),([17,9],[422,75]),([28,2],[824,90]),
         ([0,0],[29,2])]
paid=[(2,0),(32,3),(62,5),(16,4),(7,0),(28,2),(29,2),(578,25),(177,10),(3,0)]
records=[]
for i in range(1,11):
    r=load(i,"records"); s=load(i,"starts"); records.append(r)
    linked=r["linked_exact_normalized"]
    assert (linked["selected_debit"],linked["available"])==samples[i-1]
    g=s["grant"]; cur=[g["W"],g["C"]]; total=[0,0]; visits={}
    priced=[row for row in r["trace"] if "site" in row]
    for j,row in enumerate(priced):
        key=tuple(row["site"][:2]); visits[key]=visits.get(key,0)+1
        assert row["site"][2]==visits[key]
        assert cur==row["before"]
        if row["end"]=="Commit":
            assert row["request"]==row["debit"] and all(x<=y for x,y in zip(row["debit"],cur))
        else:
            assert i==10 and j==len(priced)-1 and row["debit"]==[0,0]
        cur=[v-x for v,x in zip(cur,row["debit"])]
        total=[v+x for v,x in zip(total,row["debit"])]
        assert row["available"]==cur
    assert tuple(total)==paid[i-1] and r["paid"]==total and r["remaining"]==cur
    assert len(priced)==r["priced_attempts"]
assert [row["request"] for row in records[2]["trace"] if row.get("row")=="add.natural"]==[[28,2],[29,3]]
assert records[3]["trace"][-1]["detail"]=={"positions":3,"contributions":8}
assert records[4]["trace"][-1]["detail"]=={"slot":2}
assert records[6]["remaining"]==[971,98] and sum("structural" in x for x in records[6]["trace"])==1
r=records[7]
comparison_rows=[row for row in r["trace"] if row.get("row")=="compare.same-width"]
# Independent carrier oracle: both groupings parity of the sum, enumerate all 8 triples.
truth=[(a+b+c)%2 for a,b,c in product(range(2),repeat=3)]
assert len(comparison_rows)==8
assert [row["detail"]["operands"] for row in comparison_rows]==[[x,x] for x in truth]
assert all(row["request"]==[24,2] for row in comparison_rows)
assert r["priced_attempts"]==250 and r["trace"][-1]["detail"]=={"positions":8,"contributions":8}
r=records[8]
q=[row for row in r["trace"] if row.get("row","").startswith("compare.")]
assert [row["detail"]["operands"] for row in q]==[[6,4],[2,4],[2,2]]
assert [row["request"] for row in q]==[[36,2],[25,2],[28,2]]
assert [row["request"] for row in r["trace"] if row.get("row")=="sub.natural"]==[[37,2],[32,2]]
# Independent finite divisor calculation.
assert max(d for d in range(1,5) if 6%d==0 and 4%d==0)==r["ordinary_normalized"]["result"]==2
r=records[9]
assert r["trace"][-1]["request"]==[29,3] and r["trace"][-1]["deficit"]==[0,1]
assert r["ordinary_normalized"]["stop"]=={"axis":"construction"}
print("10 selected samples and all priced prefix ledgers checked; 8 group triples independently checked by parity; Euclid result checked by finite common divisors; highlighted tariff/stop rows matched.")
