"""How often each priced row of a4-pair ends in each way, over a set.   python3 matrix.py TREE   (D = the folder of this delivery)"""
import json,lzma,os,sys,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import hand
T=sys.argv[1]+"/compiler/m2/editions/E4/tests/"
c=collections.defaultdict(collections.Counter); rep=collections.Counter(); sel=collections.Counter()
docs={json.loads(l)["start"]:json.loads(l) for l in open(T+"starts.jsonl","rb").read().split(b"\n")[:-1]}
for n,o,t in map(json.loads,lzma.open(T+"records.jsonl.xz","rb")):
    if o!="ordinary" or not t: continue
    L=[json.loads(x) for x in t.splitlines()]
    if "projection" not in L[-1]: rep[L[0]["report"]["cause"] if "report" in L[0] else str(L[0].keys())]+=1; continue
    for x in hand.walk(docs[n],"draft")[0]:
        e=x[6]; c[x[2]]["paid" if not e else e.split(":")[0].replace("refused for ","r.").replace("stopped before its quote","before").replace("stopped at hold","hold").replace("paid, then stopped","commit")]+=1
    for l in L:
        if l["kind"]=="private-structure": sel[l["transition"]]+=1
cols=["paid","r.work","r.construction","before","hold","commit"]
print("%-26s"%"",*["%7s"%x[:7] for x in cols])
for r in sorted(c): print("%-26s"%r,*["%7d"%c[r][x] for x in cols])
print(rep); print(sel)
