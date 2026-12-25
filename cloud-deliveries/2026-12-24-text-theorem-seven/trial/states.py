"""states.py K : the harness trial.c, which predicts the whole state after every call of the runtime, on the odd cases of j1 to j4"""
import joint,j1,j2,j3,j4,lab,sys,collections,concurrent.futures as cf
K=int(sys.argv[1]); sys.argv=["x","9"]
C=[c for c in list(j2.cases())+list(j3.cases())+list(j1.combos()) if "deep" not in c[0] and "2^" not in c[0]]+j4.cases(50+K,900)
C=C[K::4]; s=lab.Sum(); none=0
jobs=[]
for n,d,q in C:
    try: b=lab.bundle(d,q)["program.c"].decode()
    except Exception: continue
    try: jobs.append((n,d,lab.image(d,q)))
    except SystemExit as e: none+=1
    except Exception as e: none+=1
def one(j):
    try: return j[0],lab.run(j[2],j[1])
    except Exception as e: return j[0],e
bad=0
with cf.ThreadPoolExecutor(2) as ex:
    for n,z in ex.map(one,jobs):
        if isinstance(z,Exception): bad+=1; print("harness:",n,repr(z)[:100]); continue
        s.add(n,z)
x=s.data(); print("runs",x["runs"],"violations",x["bad"],"checks",sum(c[2] for c in x["counts"]),"exits",x["exits"],"no image",none); print("first",str(x["first"][:2])[:600])
import json; json.dump(x,open("work/states%d.json"%K,"w"))
