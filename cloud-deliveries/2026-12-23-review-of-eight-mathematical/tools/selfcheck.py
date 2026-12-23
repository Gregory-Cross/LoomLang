import sys,json,glob; from e3 import *
def cmp(doc):
    a=native(doc)
    try: P,v,W,C=from_doc(doc); b=P.run(v,W,C)
    except Exception as x: return a,repr(x)[:200]
    b=(b[0],show(b[1]) if b[0]=='result' else None)+b[2:]
    a2=(a[0],a[1] if a[0]=='result' else None)+a[2:]
    return a2,b
if __name__=='__main__':
    from collections import Counter; c=Counter()
    for f in sys.argv[1:]:
        d=json.load(open(f))
        a,b=cmp(d); k=a[0]
        if a[0] in('refused','pre-entry'): c[k]+=1; print(f[-60:],a); continue
        ok=a==b; c[k,ok]+=1
        if not ok: print(f[-60:],a,b)
    print(c)
