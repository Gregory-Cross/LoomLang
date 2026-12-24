import json,sys,glob,collections,re
rows=[json.loads(l) for p in sorted(glob.glob(sys.argv[1]+".[0-9]")) for l in open(p)]
print(len(rows)); c=collections.Counter(); ex={}; b=[]
for r in rows:
    if "not" in r: k=("NOT COMPILED",r["not"][:110],r["ordinary"][1],(r["ordinary"][3] or r["ordinary"][4] or "")[:60] if r["ordinary"][1] else "runs")
    else:
        k=(r["ordinary"][0],r["linked-exact"][0]); b.append(r["build"])
    c[k]+=1; ex.setdefault(k,r["name"])
for k,n in c.most_common(): print(n,k,ex[k])
b.sort(); print("build s, median, max:",b[len(b)//2],b[-1]) if b else 0
