"""Compare actual records without rewriting either. When byte equality fails,
report first byte and structured difference per corresponding line."""
import hashlib, json, sys
from pathlib import Path
left, right = (Path(p).read_bytes() for p in sys.argv[1:3])
def digest(x): return hashlib.sha256(x).hexdigest()
def unique(items):
    out={}
    for k,v in items:
        if k in out: raise ValueError("duplicate key: "+k)
        out[k]=v
    return out
def first_byte(x,y):
    for i,(a,b) in enumerate(zip(x,y)):
        if a!=b: return i
    return min(len(x),len(y))
def changes(path,a,b):
    if type(a)!=type(b):
        yield [path,a,b]
    elif isinstance(a,dict):
        for k in sorted(set(a)|set(b)):
            if k not in a: yield [path+[k],"<absent>",b[k]]
            elif k not in b: yield [path+[k],a[k],"<absent>"]
            else: yield from changes(path+[k],a[k],b[k])
    elif isinstance(a,list):
        if len(a)!=len(b): yield [path+["length"],len(a),len(b)]
        for i,(l,r) in enumerate(zip(a,b)):
            yield from changes(path+[i],l,r)
    elif a!=b: yield [path,a,b]
print(json.dumps({"bytes":[len(left),len(right)],"sha256":[digest(left),digest(right)],
    "byte_identical":left==right,"first_differing_offset":None if left==right else first_byte(left,right),
    "final_LF":[left.endswith(b"\n"),right.endswith(b"\n")]},sort_keys=True))
if left!=right:
    left_rows,right_rows=[json.loads(row,object_pairs_hook=unique) for row in left.splitlines()], [json.loads(row,object_pairs_hook=unique) for row in right.splitlines()]
    print(json.dumps({"line_counts":[len(left_rows),len(right_rows)]}))
    for i,(a,b) in enumerate(zip(left_rows,right_rows),1):
        delta=list(changes([],a,b))
        if delta: print(json.dumps({"line":i,"changes":delta},ensure_ascii=False,sort_keys=True))
    sys.exit(1)
