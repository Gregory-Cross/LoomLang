"""The table of matrix3.py for the frozen set and the new documents together"""
import collections,json,os,pickle,sys; S,D=os.environ["S"],os.environ["D"]; sys.path.insert(0,D+"/tools"); import hand
c=collections.defaultdict(collections.Counter); cols=["paid","r.work","r.construction","before","hold","commit"]
def add(d,t):
    r=hand.held(d,t,"draft")
    for x in r[1]:
        e=x[6]; c[x[2]]["paid" if not e else e.split(":")[0].replace("refused for ","r.").replace("stopped before its quote","before").replace("stopped at hold","hold").replace("paid, then stopped","commit")]+=1
for l in open(S+"/work/laid-e3/list").read().splitlines():
    n,o,k,doc,rec,code=l.split("\t")
    if o=="ordinary" and code=="0":
        try: add(json.loads(open(doc,"rb").read()),open(rec,"rb").read().decode())
        except json.JSONDecodeError: pass
for r in pickle.load(open(S+"/e3/rows.pkl","rb")): add(json.loads(r[3]),r[4]["ordinary"][1])
for r in sorted(c): print("%-26s"%r,*["%7d"%c[r][x] for x in cols])
