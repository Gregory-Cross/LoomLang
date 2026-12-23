# by hand: 1 entry, then d.y, d.x (3 paid). Then two events for each round of f: f.u (read), f.b (call). 200 units: 3 + 2k = 199 after k=98 rounds; one unit left pays f.u of round 99, and f.b of round 99 is refused.
import json
R=[]
for name,let in (("calls-that-wait-for-each-other-until-the-work-ends",0),("a-self-call-as-the-result-until-the-work-ends",0)):
    ev=[["d.entry",1,1,0],["d.y",1,1,0],["d.x",1,1,0]]
    for k in range(1,99): ev+=[["f.u",k,1,0],["f.b",k,1,0]]
    ev+=[["f.u",99,1,0],["f.b",99,0,0]]
    R.append(dict(name=name,events=ev,lines=[],formed=[],ending="cut work",result=None,result_name=None,paid=[200,0],selected_debit=[1,0],available=[199,0],requested=[1,0],deficits=[1,0]))
open("mine3.jsonl","w").write("".join(json.dumps(r)+"\n" for r in R))
