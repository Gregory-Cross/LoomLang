"""Compare the hand list with frozen independent page-only forecast."""
import csv,json,pathlib
D=pathlib.Path(__file__).resolve().parent
def load(name): 
    return {(x["id"],x["choice"]):x for x in csv.DictReader((D/name).open(),delimiter="\t")}
a=load("ANSWERS.tsv"); b=load("READER-R0.tsv"); starts={x["id"]:x for x in csv.DictReader((D/"CASES.tsv").open(),delimiter="\t")}
assert set(a)==set(b) and len(a)==124
def residual(r):
    s=r["disposition"]
    if s.startswith("return"):
        return (r["remaining"] if "remaining" in r else "-")
for key,x in a.items():
    y=b[key]
    got=(y["answer"],y["W"],y["C"])
    exp=(x["result"],x["W"],x["C"])
    assert got==exp,(key,got,exp)
    d=x["disposition"]
    if y["disposition"]=="pre-entry refusal":
        assert d=="pre-entry" and json.loads(y["committed"])==[0,0]
    elif y["disposition"]=="commit":
        assert json.loads(y["committed"])==[int(x["W"]),int(x["C"])]
        assert d=="return" or d=="return; remaining "+",".join(map(str,json.loads(y["remaining"])))
    else:
        assert json.loads(y["committed"])==[0,0]
        assert json.loads(y["remaining"])==list(map(int,starts[key[0]]["grant"][1:-1].split(",")))
        w=y["deficit_W"]; c=json.loads(y["deficit_C"])
        c="..".join(map(str,c)) if isinstance(c,list) else str(c)
        if y["disposition"]=="work stop":
            assert d==f"work deficit {w}; C deficit {c}; unchanged",(key,d,y)
        elif y["disposition"]=="construction stop":
            assert d==f"construction deficit {c}; unchanged",(key,d,y)
        else: raise AssertionError((key,y["disposition"]))
print("124/124 results, work, construction, disposition and supplied-balance observations agree after two pre-entry label normalizations.")
