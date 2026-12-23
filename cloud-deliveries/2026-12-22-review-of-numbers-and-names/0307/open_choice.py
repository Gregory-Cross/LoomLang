"""python3 -B open_choice.py E3NAMES DELIVERY EXTRA-STARTS.jsonl TMP
Which records depend on the open choice: does a value formed EQUAL to a value of the document (pool, canonical zero, built-in constants)
take the next number (as the author, Lean and my build have it) or the document's name? Counted from Lean's old run (`interned` with a name of the document)."""
import sys,json,subprocess
LEAN,D,X,T=sys.argv[1:5]; I=json.load(open(D+"/EXPECTED-INDEX.json")); g=lambda m:open(D+"/"+m["file"],"rb").read()[m["offset"]:m["offset"]+m["bytes"]].strip()
def go(what,docs):
    open(T,"wb").write(b"\n".join(docs)+b"\n"); k=eq=run=tot=0; names=[]
    for l,d in zip(subprocess.run([LEAN,T],capture_output=True,check=True).stdout.splitlines(),docs):
        a=[e["act"] for e in json.loads(l)["old"]["events"] if e["act"]["kind"]=="formed"]; s=json.loads(d)["start"]; h=[x for x in a if x["interned"] and x["name"][0]!="formed"]
        eq+=len(h); r=[x for x in a if x["interned"] and x["name"][0]=="formed"]; tot+=len(a); run+=len(r)
        if h: names.append((s,[x["key"][0]+":"+(str(x["key"][1]) if x["key"][0]!="case" else x["key"][1]+"."+str(x["key"][3]))+"="+str(x["name"]) for x in h]))
    print(what,len(docs),"starts,",tot,"formations,",run,"equal to one of the run,",eq,"equal to one of the document, in",len(names),"starts:")
    for n in names: print("   ",*n)
go("author's:",[g(e["start_bytes"]) for e in I]); go("extra:",[l.strip() for l in open(X,"rb")])
