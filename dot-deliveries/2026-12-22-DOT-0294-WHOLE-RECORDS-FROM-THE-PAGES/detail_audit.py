"""Independent arithmetic/detail obligations from the literal manual tape.
No import of AST model; no evaluator. Assert selected exact accesses, stages and pending context of the emitted worksheet."""
import json,pathlib,ledger_a as la
P=pathlib.Path(__file__).parent
count=0
def eq(x,y,label):
 global count
 count+=1
 assert x==y,(label,x,y)
def event(rows,site):return next(r for r in rows if r["kind"]=="private-event" and r["facts"]["site"]==site)
def det(rows,site):return event(rows,site)["evidence_model"]
def state(rows,site):return event(rows,site)["facts"]
D={}
for i in range(1,13):
 rows=[json.loads(x) for x in (P/f"RECORD-A{i:02}.jsonl").read_text().splitlines()]
 D[i]=rows
 manual,terminal=la.derive(i)
 eq(len(rows),len(manual)+1,("line count",i))
 last=[0,0]
 for u,r in zip(manual,rows):
  e=r['evidence_model']
  if "row" not in u:continue
  before=u["before"];w,c=u["request"];st=u["status"];row=u["row"]
  ar=row in ("add.natural","sub.natural")
  pc=(not ar and c!=0)
  funded=st=="paid"
  expected_check={"work_affordable":before[0]>=w}
  if pc or (ar and st!="work"):expected_check["construction_affordable"]=before[1]>=c
  eq(e["check"],expected_check,(i,row,"check"))
  expected=["Quote","PairCheck" if pc else "WorkCheck"]
  h=[];rel=[]
  if ar and st!="work":
   expected+=["WorkHold","SizePass","ConstructionCheck"];h.append([w,0])
   if not funded:expected.append("Release");rel.append([w,0])
  if funded:expected+=["FullHold","Stage","Commit"];h.append([w,c])
  eq(e["fragments"],expected,(i,row,"fragments"))
  eq(e["holds"],h,(i,row,"holds"));eq(e["released_holds"],rel,(i,row,"released"))
  eq(e["outstanding_at_end"],[0,0],(i,row,"outstanding"))
  eq(e["last_debit_before"],last,(i,row,"last debit"))
  eq(e["last_paid_event_before"],u["committed_prefix"] or None,(i,row,"last event"))
  eq(e["deficits"],[max(0,w-before[0]),"OPEN" if c=="OPEN" else max(0,c-before[1])],(i,row,"deficits"))
  if funded:last=u["event_debit"]
  if "quote_headers" in e and row!="length.tuple":
   for hdr in e["quote_headers"]:
    if row!="length.wrong-kind":eq(set(hdr)-{"reference","width","kind"},set(),(i,row,"no tag or payload in h"))
# Independent direct calculations of key natural price parts and reads.
for s,a,b,R,T,gamma in [('d.a',2,1,3,16,6),('d.b',2,2,3,16,6),('d.c',1,2,1,16,6),('d.u',2,2,3,16,5),('d.v',1,2,3,16,1),('d.w',2,2,3,16,5)]:
 p=det(D[1],s)["price_parts"]
 eq([p[k] for k in ("a","b","R","T","gamma")],[a,b,R,T,gamma],s)
 eq(sum((a,b,R,T,gamma)),state(D[1],s)["request"][0],s+" tariff")
eq(det(D[1],"d.a")["digits"]["size_pass"]["ordered_reads"],[[1,0,0],[2,0,1],[1,1,1]],"2+1 size")
eq(det(D[1],"d.b")["digits"]["size_pass"]["ordered_reads"],[[1,0,0],[2,0,0],[1,1,1],[2,1,1]],"2+2 size")
eq(det(D[1],"d.a")["stage_digits_low_first"],"11","3 emission")
eq(det(D[1],"d.b")["stage_digits_low_first"],"001","4 emission")
eq(det(D[1],"d.c")["stage_digits_low_first"],"0","canonical zero")
eq(det(D[1],"d.u")["comparison_digit_reads"],[[1,1,1],[2,1,1],[1,0,0],[2,0,1]],"equal width 2<3")
eq(det(D[1],"d.v")["comparison_digit_reads"],[],"unequal width 1<2")
eq(det(D[1],"d.w")["comparison_digit_reads"],[[1,1,1],[2,1,1],[1,0,0],[2,0,0]],"equal 2=2")
eq(det(D[1],"d.r")["price_parts"],{"h":[2,3,1,1,1,1],"s":9,"j":6,"constant":1},"tuple contributions")
eq(det(D[2],"d.a")["position_check"],{"arity":2,"inside":True},"inside")
eq(det(D[2],"d.a")["slot_read"],{"position_zero_based":0,"reference":"one"},"inside slot")
eq(det(D[2],"d.b")["position_check"],{"arity":2,"inside":False},"outside")
eq(det(D[2],"d.b")["slot_read"],None,"outside no slot")
eq(det(D[2],"d.c")["position_check"],"wrong-kind-no-position-test","wrong kind")
eq(det(D[2],"d.d")["price_parts"],{"arity":2,"bits_arity":2,"constant":1},"length")
eq([state(D[2],s)["interned"] for s in ("d.j","d.k","d.m")],[True,False,True],"formation hit/miss/hit")
eq(state(D[2],"d.k")["result"],state(D[2],"d.m")["result"],"same formed identity")
eq(det(D[3],"d.z")["assignments"],[7],"outer call producer")
eq(det(D[3],"f.again")["assignments"],[10],"jump call producer")
eq(det(D[3],"f.again")["tail_self_replacement"],True,"tail call")
eq(det(D[3],"d.yr")["source"]["binding_origin"],8,"let body original caller producer")
eq(det(D[5],"d.call")["pending"][0]["completed"][0]["contribution"],1,"pending contribution")
eq(det(D[5],"d.call")["assignments"],[3],"refused call assignment")
eq([r["facts"]["site"] for r in D[6] if r["kind"]=="private-structure" and r["facts"]["structure"]=="analysis-subject-cut"],["d.i","d.a"],"inside out")
eq(det(D[7],"d.r")["construction_width_set"],[2,3],"width-only S")
eq(det(D[7],"d.r")["construction_deficit_image"],[0,1],"width-only D")
eq(det(D[7],"d.r")["digits"],{"size_pass":"unreached","emit_pass":"unreached"},"no unfunded digits")
eq(det(D[8],"d.r")["released_holds"],[[27,0]],"sizing release")
eq(det(D[9],"d.r")["deficits"],[5,2],"joint deficit")
eq(det(D[10],"d.r")["deficits"],[0,1],"case shortage")
eq(det(D[11],"d.r")["comparison_digit_reads"],[],"unfunded comparison")
eq(D[12][0]["report"]["locus"],{"kind":"export","export":"b"},"preentry")
print("PASS",count,"independent detailed equality checks; no checked actual wire")
