"""Exact price comparison of matched model and actual records. Reporting ratios only."""
import json,collections
from fractions import Fraction
from pathlib import Path
m=[json.loads(l) for l in open("MODEL.jsonl")]
n=[json.loads(l) for l in open("NATIVE.jsonl")]
assert len(m)==len(n)==10000 and [x["i"] for x in m]==[x["i"] for x in n]==list(range(10000))
def describe(rows,k):
 exact=collections.Counter();sum_ex=[0,0,0];max_ex=[0,0,0];lower=[0,0,0];zeros=[0,0,0];ratio=[Fraction(0)]*3
 for x,y in rows:
  b=x[k]["bounds"];p=b["prefix"];a=y["paid"];w=y["width"]
  assert all(l<=v<=h for l,v,h in zip(p[0],a,p[1]))
  exact["triple"]+=p[0]==p[1]==a;exact["upper-triple"]+=p[1]==a
  for j in range(3):
   ex=p[1][j]-a[j];sum_ex[j]+=ex;max_ex[j]=max(max_ex[j],ex)
   lower[j]+=a[j]-p[0][j]
   exact[f"interval{j}"]+=p[0][j]==a[j]==p[1][j]
   exact[f"upper{j}"]+=p[1][j]==a[j]
   if a[j]:ratio[j]=max(ratio[j],Fraction(p[1][j],a[j]))
   elif p[1][j]:zeros[j]+=1
  if w is not None:
   exact["returns"]+=1
   v=b["result_width"];assert v[0]<=w<=v[1]
   exact["width-exact"]+=v[0]==w==v[1];exact["width-upper"]+=v[1]==w
 return dict(n=len(rows),exact=dict(exact),sum_upper_excess=sum_ex,max_upper_excess=max_ex,sum_lower_gap=lower,zero_actual_positive_upper=zeros,max_ratio=[str(x) for x in ratio])
pairs=list(zip(m,n))
assert all(y["status"]!="unknown" and y["inside_a"] and y["inside_b"] and y["model_match"] for _,y in pairs)
groups=collections.defaultdict(list)
for x,y in pairs:groups[x["shape"]].append((x,y))
data={}
for k,rows in groups.items():
 data[k]={"A":describe(rows,"a"),"B":describe(rows,"b"),"status":dict(collections.Counter(y["status"] for _,y in rows)),"cross_refusals":sum(x["b"]["check_a"][0]!="CONDITIONAL" for x,y in rows),"different_bounds":sum(x["a"]["bounds"]!=x["b"]["bounds"] for x,y in rows)}
data["ALL"]={"A":describe(pairs,"a"),"B":describe(pairs,"b"),"status":dict(collections.Counter(y["status"] for _,y in pairs))}
d=[dict(i=x["i"],shape=x["shape"],a=x["a"]["bounds"],b=x["b"]["bounds"],a_on_b=x["b"]["check_a"],actual={k:y[k] for k in ("status","paid","width","inside_a","inside_b")},input_sha=x["sha"]) for x,y in pairs if x["a"]["bounds"]!=x["b"]["bounds"] or x["b"]["check_a"][0]!="CONDITIONAL"]
Path("STATS.json").write_text(json.dumps(data,indent=2)+"\n")
Path("DISAGREEMENTS.jsonl").write_text("".join(json.dumps(x,separators=(",",":"))+"\n" for x in d))
print("all statuses",data["ALL"]["status"],"cross differences",len(d))
lines=["# Actual price slack by frozen shape","", "SOURCE (actual Linux 10,000). Mean upper excess = sum(U−actual)/number of offers; max positive actual W ratio; construction actual=0 with upper>0 counted separately. Triple exact means each interval singleton equal actual. Width exact denominator returns only. All prices exact integer arithmetic; ratios for reporting only.","",
"| Shape | A/B exact triples of 1000 | A/B mean W excess | A/B max W excess | A/B max W ratio | A/B mean C excess | A/B mean E excess | A/B zero C actual, positive upper | A/B exact widths / returns |",
"|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
for k,z in data.items():
 A,B=z["A"],z["B"]
 mean=lambda v,j:format(float(Fraction(v["sum_upper_excess"][j],v["n"])),".3f")
 lines.append(f"| {k} | {A['exact'].get('triple',0)}/{B['exact'].get('triple',0)} | {mean(A,0)}/{mean(B,0)} | {A['max_upper_excess'][0]}/{B['max_upper_excess'][0]} | {A['max_ratio'][0]} ; {B['max_ratio'][0]} | {mean(A,1)}/{mean(B,1)} | {mean(A,2)}/{mean(B,2)} | {A['zero_actual_positive_upper'][1]}/{B['zero_actual_positive_upper'][1]} | {A['exact'].get('width-exact',0)}/{B['exact'].get('width-exact',0)} / {A['exact'].get('returns',0)} |")
Path("STATS.md").write_text("\n".join(lines)+"\n")
print("\n".join(lines))
