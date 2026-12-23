"""Check the page's stated actual data against bound first capture and repeat log."""
import pathlib,json
p=pathlib.Path(__file__).resolve().parent
s=(p/"FIRST-EXAMPLE.md").read_text(); assert len(s.splitlines())<=150
e=json.load(open(p/"EVENT.json"));assert e["event"]=="literal" and e["definition"]=="check" and e["occurrence"]=="s046"
assert e["balances_before"]==[1,0] and e["event_debit"]==[1,0] and e["committed_pair"]==[201,14] and e["committed_prefix_before"]==49 and e["committed_prefix_after"]==50 and e["settled"]==[0,0]
r={x["start"]:x for x in json.load(open(p/"EXPECTED.json")) if x["observer"]=="linked-exact"}
for n in ("scalar-unit","scalar-contradiction","full-half","full-contradiction"):
 x=r[n]; assert x["projection"]["result"] in s and f"{x['paid'][0]},{x['paid'][1]}" in s
assert r["scalar-unit-W-minus-one"]["outcome"]=="work-stop"
assert "scalar-unit-W-minus-one linked-exact: work-stop {'axis': 'work'}, paid [200, 14], commits 49; MATCH" in s
assert "60/60 records match frozen predictions and exact captures" in (p/"replay.log").read_text()
assert json.load(open(p/"SYSTEM-BINDING.json"))["exact_system_equal"] is False
print("page",len(s.splitlines()),"lines; 4 displayed results/costs, event, one-less work and external mismatch match actual captures")
