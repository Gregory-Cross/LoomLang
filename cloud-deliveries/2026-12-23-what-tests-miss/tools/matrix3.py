"""The table of matrix.py for edition 3 and its frozen set, from the records that lab.laid keeps in LOOM_WORK (bank_ml.edition3(False) makes them)."""
import json,os,sys,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import hand,lab
T=lab.TREE/"compiler/m2/editions/E3/tests"; c=collections.defaultdict(collections.Counter); bad=collections.Counter(); W=lab.WORK/"laid-e3"
for l in (W/"list").read_text().splitlines():
    n,o,k,doc,rec,code=l.split("\t")
    if o!="ordinary" or code!="0": continue
    t=open(rec,"rb").read().decode()
    try:
        d=json.loads(open(doc,"rb").read()); r=hand.held(d,t,"draft")
    except Exception as e: bad[repr(e)[:60]]+=1; print(n,repr(e)[:90]); continue
    if r[0]: bad[r[0][:20]]+=1; (not r[0].startswith("no run")) and print(n,r[0][:120])
    for x in r[1]:
        e=x[6]; c[x[2]]["paid" if not e else e.split(":")[0].replace("refused for ","r.").replace("stopped before its quote","before").replace("stopped at hold","hold").replace("paid, then stopped","commit")]+=1
cols=["paid","r.work","r.construction","before","hold","commit"]
print("%-26s"%"",*["%7s"%x[:7] for x in cols])
for r in sorted(c): print("%-26s"%r,*["%7d"%c[r][x] for x in cols])
print(bad)
