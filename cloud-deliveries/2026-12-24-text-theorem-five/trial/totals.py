import json,glob,collections,re
for t in ("e3","e4"):
    c,k,b=collections.Counter(),collections.defaultdict(collections.Counter),0; runs=0; ex=collections.Counter(); same=0
    for f in glob.glob("logs/%s-*.json"%t):
        x=json.load(open(f)); runs+=x["runs"]; b+=x["bad"]; same+=x["bare_equal"]; ex.update(x["exits"])
        for s,w,n,_ in x["counts"]: c[s]+=n; k[s][re.sub(r"^(step |tail )?(.*)",r"\1\2",w)]+=n
    print("##",t,"runs",runs,"bad",b,"exits",dict(ex),"same as bare",same,"checks",sum(c.values()))
    for s in sorted(c): print(s,c[s], dict(k[s]) if not s.startswith(("7","8","9","0")) else "")
