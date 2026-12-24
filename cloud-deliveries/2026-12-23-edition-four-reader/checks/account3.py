"""account3.py ROWS : the same question as account.py for edition 3's set, with the long_rows.py that ROWS names"""
import sys,json,collections,importlib.util
from concurrent.futures import ThreadPoolExecutor
import both
M=both.TREE/"compiler/m2"; sys.path[:0]=[str(M/"development"),str(M/"machine"),str(M)]
import stream_compare_test as K, a1_emit
s=importlib.util.spec_from_file_location("long_rows",sys.argv[1]); L=importlib.util.module_from_spec(s); sys.path.insert(0,str(M/"development")); s.loader.exec_module(L)
sys.set_int_max_str_digits(0)
docs={}
for p in sorted((M/"editions/E3/tests/documents").rglob("*")):
    if p.is_file():
        try: d=json.loads(p.read_bytes())
        except Exception: continue
        if isinstance(d,dict) and "program" in d and "reading" not in d: docs[p.name]=d
def one(n):
    d=docs[n]
    try: x,out,err,live=both.compiled(both.image(d,"production"),d,"ordinary")
    except Exception as e: return n,"no image",None,None
    if x!=0 or b'"result"' not in out.splitlines()[-1]: return n,"no result",None,None
    try: got=L.measured(out.splitlines(True),a1_emit.written(d),"ordinary",1<<40)[1]
    except Exception as e: return n,"measured "+repr(e)[:90],None,None
    said=[live[k] for k in("pool_acquired","owners_acquired","blocks_allocated")]
    return n,"same" if got==said else "OTHER",(got,said),b'"rule-selection"' in out
with ThreadPoolExecutor(4) as ex: r=list(ex.map(one,docs))
print(len(docs),collections.Counter((x[1],x[3]) for x in r)); print([x[::2] for x in r if x[1]=="OTHER"][:6])
