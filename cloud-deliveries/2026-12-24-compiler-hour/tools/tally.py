import json,glob,os,collections,sys
for s in sys.argv[1:]:
    r=[json.loads(l) for p in glob.glob(s+".[0-9]") for l in open(p)]; c=collections.Counter(); why=collections.Counter()
    for x in r:
        o,l=x["ordinary"],x["linked-exact"]
        if "not" in x:
            k="not compiled, evaluator runs" if o[1]==0 else "not compiled, evaluator refuses"
            if o[1]==0: why[x["not"][:90]]+=1
        elif o[0].startswith("BOTH") and l[0].startswith("BOTH"): k="compiled, both refuse"
        elif o[0]=="SAME" and (l[0]=="SAME" or l[0].startswith("BOTH")): k="same record"
        else: k=o[0]+"/"+l[0]; why[k+" "+x["name"]+" "+str(o[7])[:80]]+=1
        c[k]+=1
    print(s,sum(c.values()),dict(c)); [print("   ",n,w) for w,n in why.most_common()]
