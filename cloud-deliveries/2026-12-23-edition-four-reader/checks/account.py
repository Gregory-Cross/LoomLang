"""account.py NAME-FILTER.. : for each document of the set that ends in a result: is long_rows' account at the end what the compiled program says itself?"""
import sys,json,lzma,collections
from concurrent.futures import ThreadPoolExecutor
import both
M=both.TREE/"compiler/m2"; sys.path[:0]=[str(M/"development"),str(M/"machine"),str(M)]
import stream_compare_test as K, long_rows as L, a1_emit
sys.set_int_max_str_digits(0)
SET=M/"editions/E4/tests"; docs={json.loads(l)["start"]:json.loads(l) for l in (SET/"starts.jsonl").read_bytes().split(b"\n")[:-1]}
rec={}
for l in lzma.open(SET/"records.jsonl.xz","rt",encoding="utf-8",newline="\n"):
    n,o,t=json.loads(l)
    if o=="ordinary" and t and '"result"' in t.splitlines()[-1]: rec[n]=t.encode()
def one(n):
    d=docs[n]
    try: x,out,err,live=both.compiled(both.image(d,"production"),d,"ordinary")
    except Exception as e: return n,"no image "+type(e).__name__,None,None
    if x!=0 or out!=rec[n]: return n,"other run %s"%x,None,None
    try: got=L.measured(out.splitlines(True),a1_emit.written(d),"ordinary",1<<40)[1]
    except Exception as e: return n,"measured: "+repr(e)[:100],None,None
    said=[live[k] for k in("pool_acquired","owners_acquired","blocks_allocated")]
    ev={json.loads(l).get("primitive",{}).get("route") for l in out.splitlines()}
    return n,"same" if got==said else "OTHER",(got,said),ev
with ThreadPoolExecutor(4) as ex: r=list(ex.map(one,rec))
print(collections.Counter(x[1] for x in r)); print("routes in the runs that agree:",dict(collections.Counter(e for x in r if x[1]=="same" for e in x[3] if e)))
for x in [x for x in r if x[1]!="same"][:12]: print(x[:3])
