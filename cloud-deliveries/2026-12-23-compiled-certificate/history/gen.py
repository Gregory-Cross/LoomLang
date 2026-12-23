"""gen.py COPY DOCS.jsonl OUT.json : run the writer of COPY/compiler on each document, both modes; keep text, flags or its refusal."""
import sys,json,pathlib
sys.dont_write_bytecode=True
copy,docs,out=sys.argv[1:4]
sys.path.insert(0,copy+"/compiler/m2/machine")
import a1_emit
res=[]
for l in open(docs):
    raw=(json.dumps(json.loads(l),separators=(",",":"))+"\n").encode()
    r={}
    for m in ("production","development"):
        try:
            t,meta=a1_emit.emit(raw,m);r[m]=t.decode();r[m+"_flags"]=meta["flags"]
        except ValueError as e:r[m+"_refused"]=str(e)
        except Exception as e:r[m+"_refused"]="CRASH "+repr(e)
    res.append(r)
json.dump(res,open(out,"w"))
