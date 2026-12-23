import json,re
from collections import Counter
import sys; O=sys.argv[1]+'/'    # the output folder
same={"F01":["E277"],"F03":["review 4-faults/E06"],"F04":["E300","review 4-faults/E18"],"F07":["E295"],"F08":["E242 (the same up to 62 bits)"],"F10":["patch 4/E15"],"F12":["O05"],"F13":["E258, F20 (they leave out every unrooted natural, mine only zero)"],"F16":["E078"],"F17":["E066"],"C02":["C006"],"C06":["C059 (casefold for lower)"],"C07":["C063"]}
other={"F11":["C030, for compiled programs"],"C05":["M044, for the evaluator"]}
near={"F09":"E021 is near: no range ground when the descriptor is outside the program","C04":"C029 is near: the same slip for priced visits","F14":"E015 and E259 are near","F20":"author F29 is near: it accepts opener 65","F18":"E214 is near: the carry of an addition"}
s3=json.load(open('stage3.json')); ext={x["fault"]:x for x in json.load(open('extensions.json'))}; tw={x["id"][2:]:x for x in json.load(open('twins.json'))}
rows=[]
for r in json.load(open('stage2.json')):
    k=r["id"]; names=sorted(set(re.findall(r'^FAILED (\S+?), ',open('runs/%s.txt'%k).read(),re.M)))
    assert len(names)==r["documents"]
    y=dict(id=k,side=r["side"],guess=r["guess"],result="seen" if r["noticed"] else "missed",run_exit=r["exit"],noticed_by=names,
      in_the_lists="same fault" if k in same else "same fault on the other side" if k in other else "no")
    if k in same or k in other: y["listed_as"]=same.get(k) or other[k]
    if k in near: y["near"]=near[k]
    if r["side"]=="compiled": y["witness"]="unchanged tree agrees with the evaluator, planted tree differs"; assert not any('DIFFERS' in l for l in r["witness_right_tree"]) and any('DIFFERS' in l for l in r["witness_faulty_tree"])
    if k in s3: y["new_document"]=s3[k]["document"]; y["set_with_new_documents"]=dict(exit=s3[k]["exit"],noticed_by=s3[k]["noticed_by"],first=s3[k]["first"])
    if k in ext: y["an_existing_document_extended"]={a:b for a,b in ext[k].items() if a!="fault"}
    if k in tw: y["planted_in_the_evaluator"]=dict(noticed_by_288=tw[k]["noticed_by_288"],noticed_by_298=tw[k]["noticed_by_298"])
    rows.append(y)
open(O+'results.jsonl','w').write("".join(json.dumps(y,ensure_ascii=False)+"\n" for y in rows))
print(Counter((y["in_the_lists"],y["result"]) for y in rows)); print(Counter((y["side"],y["in_the_lists"],y["result"]) for y in rows)); print(Counter((y["guess"],y["result"]) for y in rows))
def wilson(k,n,z=1.96):
    p=k/n;d=1+z*z/n;c=(p+z*z/2/n)/d;h=z*((p*(1-p)/n+z*z/4/n/n)**.5)/d;return round(c-h,2),round(c+h,2)
print(wilson(10,15),wilson(10,17),wilson(10,30))
