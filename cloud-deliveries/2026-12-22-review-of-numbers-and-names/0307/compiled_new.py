"""python3 -B compiled_new.py REPO REF NEWREF SHARED COMPILED DELIVERY EXTRA-STARTS.jsonl NEW_FOLDER
COMPILED: shared/compiled of the review of stops and refusals. Builds the compiled programs of the 40 starts and of the extra ones (rules excepted),
as they are, and with eight edits of the C text: no lookup finds a name, and `interned` is not printed. Compared whole, both observers, both builds:
as it is with REF, edited with NEWREF, and for the 40 (linked-exact) edited with the author's bytes. Planted: seven edits, the lookup for tuples and cases left in."""
import sys,json,collections,copy
from pathlib import Path
REPO,REF,NEW,SH,C,D,X,OUT=sys.argv[1:9]; sys.path[:0]=[C,SH]; import linux_images,ref
A=linux_images.load(REPO); import a1_emit; out=Path(OUT); out.mkdir(); build=A.workshop(out)[0]
g=lambda m:(Path(D)/m["file"]).read_bytes()[m["offset"]:m["offset"]+m["bytes"]]
docs=[(g(e["start_bytes"]),g(e["expected"])) for e in json.load(open(D+"/EXPECTED-INDEX.json"))]+[(l,None) for l in open(X,"rb")]
R="m1_runtime.c"; Q='P(e->hit?"true":"false");'
cont=(R,"    const content *found=find_content(r,b,hash);","    const content *found=find_content(r,b,hash); found=NULL;")
EDIT=[(R,"    key *found=lookup(r,&b->n);","    key *found=lookup(r,&b->n); found=NULL;"),(R,"    const key *found=lookup(r,&b->n);","    const key *found=lookup(r,&b->n); found=NULL;"),
 ("m1_records.c",'P(",\\"interned\\":"); '+Q+' }','}'),("m1_records.c",'\\"tuple\\"},\\"interned\\":"); '+Q,'\\"tuple\\"}");'),("m1_records.c",'P("\\",\\"interned\\":"); '+Q,'P("\\"");'),
 ("a1_order.h",'\\"case\\"},\\"interned\\":"); '+Q,'\\"case\\"}");'),("a1_case.h",'P(",\\"interned\\":"); '+Q,'')]
def run(image,d,o):
    try: w=a1_emit.prepare(d,o)[1]
    except ValueError as x: return str(x)
    c,t,e,l=linux_images.child(image,w); return t.encode() if (c,e)==(0,"") and l["blocks_allocated"]==l["blocks_freed"] and l["owners_acquired"]==l["owners_released"] else (c,e,l)
n=collections.Counter(); bad=[]
for raw,given in docs:
    d=json.loads(raw); raw=raw.strip()
    if any("rules" in f for f in d["program"]["definitions"].values()): n["with rules, not compiled"]+=1; continue
    n["starts"]+=1
    for m in("development","production"):
        try: im={k:build(d["start"]+k,d,m,v) for k,v in(("now",[]),("new",EDIT+[cont]),("plant",EDIT))}
        except (SystemExit,Exception) as x: bad.append((d["start"],m,repr(x)[-300:])); break
        for o in("ordinary","linked-exact"):
            p,q=ref.run(REF,raw,o)[1],ref.run(NEW,raw,o)[1]
            a,b=run(im["now"],raw,o)==p,run(im["new"],raw,o)==q; n["runs"]+=1; n["now = present evaluator"]+=a; n["edited = scratch evaluator"]+=b
            if given and o=="linked-exact": n["runs against the author's bytes"]+=1; n["edited = the author's bytes"]+=run(im["new"],raw,o)==given
            n["planted: tuple lookup left in, differs"]+=run(im["plant"],raw,o)!=q
            if not(a and b): bad.append((d["start"],m,o,a,b,str(run(im["new"],raw,o))[:200]))
for k,v in n.items(): print("%5d %s"%(v,k))
print("bad",len(bad),bad[:5]); sys.exit(bool(bad))
