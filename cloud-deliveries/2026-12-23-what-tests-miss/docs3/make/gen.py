"""The documents of e3.py, run with main's evaluator and judged by the second sources -> S/e3/rows.pkl, judged.json"""
import json,os,sys; S,D=os.environ["S"],os.environ["D"]; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),D+"/tools"]
import build
build.load(D+"/docs3"); rows=build.make(S+"/e3/ev/evaluator",sys.argv[1] if len(sys.argv)>1 else "")
import pickle; pickle.dump(rows,open(S+"/e3/rows.pkl","wb")); print(len(rows),sum(len(r[3]) for r in rows),sum(len(r[4][o][1]) for r in rows for o in r[4]))
import sources,collections
j=sources.judge([(r[0],r[3].decode().rstrip("\n"),o,*r[4][o]) for r in rows for o in r[4]])
for w in ("writer","ev4","rust","hand"): print(w,collections.Counter(v.get(w,"-") for v in j.values()))
json.dump([[n,o,v] for (n,o),v in j.items()],open(S+"/e3/judged.json","w"))
for r in rows:
    L=r[4]["ordinary"][1].splitlines(); p=json.loads(L[-1]); print(r[0],len(L),len(r[4]["ordinary"][1]),str(p.get("projection",{}).get("result",p.get("projection",{}).get("stop",p.get("report"))))[:60],json.loads(r[3])["grant"])
