"""Reproducible bounded single-change documents. No implementation input or imports."""
from pathlib import Path
import json, copy, hashlib, collections
from reader import read
D=Path(__file__).resolve().parent
class Raw:
    def __init__(self,text): self.text=text
class Pairs:
    def __init__(self,pairs):self.pairs=pairs
def emit(x):
    if isinstance(x,Raw):return x.text
    if isinstance(x,Pairs):return "{"+",".join(emit(k)+":"+emit(v) for k,v in x.pairs)+"}"
    if type(x)==dict:return emit(Pairs(list(x.items())))
    if type(x)==list:return "["+",".join(emit(z) for z in x)+"]"
    return json.dumps(x,ensure_ascii=False,separators=(",",":"))
def get(x,path):
    for k in path:x=x[k]
    return x
def change(x,path,value):
    if not path:return value
    z=copy.deepcopy(x);get(z,path[:-1])[path[-1]]=value;return z
def remove(x,path):
    z=copy.deepcopy(x);del get(z,path[:-1])[path[-1]];return z
def pointer(path):
    return "/"+"/".join(str(k).replace("~","~0").replace("/","~1") for k in path) if path else ""
def locations(x,p=()):
    yield p,x
    if type(x)==dict:
        for k,v in x.items():yield from locations(v,p+(k,))
    elif type(x)==list:
        for k,v in enumerate(x):yield from locations(v,p+(k,))
def singles(x):
    for path,v in locations(x):
        if path:
            parent=get(x,path[:-1]);k=path[-1]
            yield path,"left-out",remove(x,path)
            if type(parent)==dict:
                pair=[]
                for a,b in parent.items():
                    pair.append((a,b))
                    if a==k:pair.append((a,b))
                yield path,"duplicate-name",change(x,path[:-1],Pairs(pair))
                # Fixed members and data keys share lexical form; rename is a
                # different single change from adding a new member.
                renamed={("unknown_name" if a==k else a):b for a,b in parent.items()}
                if "unknown_name" not in parent: yield path,"rename-member",change(x,path[:-1],renamed)
            else:
                a=parent[:];a.insert(k,copy.deepcopy(v))
                yield path,"one-part-more",change(x,path[:-1],a)
                if k+1<len(parent):
                    a=parent[:];a[k],a[k+1]=a[k+1],a[k]
                    yield path,"adjacent-exchange",change(x,path[:-1],a)
        if type(v)==dict:
            a=copy.deepcopy(v);a["unknown_name"]=None
            yield path,"unknown-name-added",change(x,path,a)
            raw=emit(v)
            yield path,"wrong-bracket",change(x,path,Raw("["+raw[1:]))
            yield path,"wrong-container-kind",change(x,path,list(v.values()))
            yield path,"null",change(x,path,None)
            # A distinct additional map entry with a representative from
            # the existing map. Where the object is fixed, unknown member.
            if v and path and path[-1] in ("pool","admissions","definitions","sites","declarations"):
                a=copy.deepcopy(v);a["other_label"]=copy.deepcopy(next(iter(v.values())))
                yield path,"map-extra-typed",change(x,path,a)
        elif type(v)==list:
            if not v:
                yield path,"one-part-more-empty",change(x,path,[None])
            yield path,"wrong-bracket",change(x,path,Raw("{"+emit(v)[1:]))
            yield path,"wrong-container-kind",change(x,path,{"0":v[0]} if v else {})
            yield path,"null",change(x,path,None)
        elif type(v)==int:
            for k,a in [("number-as-text",str(v)),("number-as-true",True),("number-as-false",False),("fraction",Raw("0.5")),("negative",Raw("-1")),("leading-zero",Raw("0"+str(v))),("large-natural",10**80),("zero",0),("successor",v+1),("null",None)]:
                if type(a)==type(v) and a==v:continue
                yield path,k,change(x,path,a)
        elif type(v)==str:
            for k,a in [("text-as-number",0),("empty-text",""),("changed-text","other_label"),("null",None)]:
                if type(a)==str and a==v:continue
                yield path,k,change(x,path,a)
            if path and path[-1]=="profile":
                yield path,"other-E3-profile",change(x,path, "a3a-pair" if v=="a3b-pair" else "a3b-pair")
            if path and path[-1]=="after":
                for a in ("before-quote","hold","commit"):
                    if a!=v:yield path,"other-schedule-phase-"+a,change(x,path,a)
        elif v is None:
            yield path,"null-as-number",change(x,path,0)
            yield path,"null-as-text",change(x,path,"other_label")
    # Explicitly named forbidden legacy member names, not one generic representative.
    for name in ("fixture_key","statement","result_maps","admission_mode","rule_mode","guard_mode","reading"):
        a=copy.deepcopy(x);a[name]="other_label"
        yield (name,),"forbidden-E3-member",a
    # Empty grant has two deleted members yet represents one absent allowance condition;
    # included in the separately selected interaction controls, not singles.

def two(x):
    # Ground masking/priority selected from E3 75,102,104-108,112.
    y=copy.deepcopy(x);y["grant"]={}
    yield "both-grants-absent",y
    y=copy.deepcopy(x);y["selection"][1]="other_label";y["selection"][2]=0
    yield "unknown-selection-and-zero",y
    y=copy.deepcopy(x);del y["grant"]["W"];y["selection"][2]="1"
    yield "malformed-before-missing-grant",y
    y=copy.deepcopy(x);del y["grant"]["C"];del y["admissions"][y["offered"][0]]
    yield "two-independent-grounds",y
    y=copy.deepcopy(x);y["grant"]["new_member"]=0;del y["grant"]["W"]
    yield "unknown-member-before-grant-ground",y
    y=copy.deepcopy(x);del y["grant"]["W"];y["selection"][1]="other_label"
    yield "missing-grant-and-unknown-selection",y
    if type(x["declarations"])==list and x["declarations"]:
        y=copy.deepcopy(x);old=y["declarations"][0];y["declarations"].append(old[:]);y["declarations"][0][1]=0
        yield "duplicate-suppresses-resolved-count",y

class Shards:
    def __init__(self,stem):
        self.stem=stem;self.i=0;self.n=0;self.f=None
    def write(self,row):
        s=json.dumps(row,ensure_ascii=True,separators=(",",":"))+"\n";n=len(s.encode())
        if not self.f or self.n+n>220000:
            if self.f:self.f.close()
            self.i+=1;self.n=0;self.f=(D/f"{self.stem}-{self.i:02}.jsonl").open("w",encoding="utf-8")
        self.f.write(s);self.n+=n
    def close(self):
        if self.f:self.f.close()
def main():
    table=Shards("TABLE");digests=Shards("DIGESTS")
    examples={};opens=[];counts=collections.Counter();kinds=collections.Counter();bases=collections.Counter()
    docs=0;size=0;distinct=set();schema=0;multi=0
    def row(base,path,kind,x):
        nonlocal docs,size,schema,multi
        raw=(emit(x)+"\n").encode("utf-8")
        if docs+1>5000 or size+len(raw)>5_000_000:
            raise SystemExit("CAPPED full table before next case "+base+" "+pointer(path)+" "+kind)
        docs+=1;size+=len(raw);digest=hashlib.sha256(raw).hexdigest();distinct.add(digest)
        ident=f"doc-{docs:04}";answers={o:read(raw,o) for o in ("ordinary","linked-exact")}
        if kind.startswith("two:"):multi+=1
        for o,r in answers.items():
            counts[(o,r["status"])]+=1
            if r["status"]=="PRE_ENTRY":counts[(o,"ground-count:"+str(r["count"]))]+=1
            if r["status"]=="OPEN":opens.append((ident,o,r))
        kinds[kind]+=1;bases[base]+=1
        sensitive=kind in ("number-as-text","text-as-number","number-as-true","number-as-false","duplicate-name","one-part-more","unknown-name-added","forbidden-E3-member") and any(r["status"]=="REFUSAL" for r in answers.values())
        if sensitive:schema+=1
        for o,r in answers.items():
            reasons=[(g["reason"],g["source"]) for g in r["grounds"]] if r["status"]=="PRE_ENTRY" else [(r["reason"],r["source"])]
            for reason,source in reasons:
                if reason not in examples or len(raw)<len(examples[reason][0]):
                    examples[reason]=(raw,ident,base,pointer(path),kind,o,source)
        table.write({"id":ident,"base":base,"place":pointer(path),"change":kind,"expected_INFERENCE":answers,"strict_schema_distinction":sensitive})
        digests.write({"id":ident,"bytes":len(raw),"sha256":digest})
    for p in sorted((D/"bases").glob("*.json")):
        x=json.loads(p.read_bytes())
        for path,k,y in singles(x):row(p.stem,path,k,y)
        for k,y in two(x):row(p.stem,(),"two:"+k,y)
    table.close();digests.close()
    # Greedy first-order shortest representatives by reason; deduplicate same bytes.
    # This is an upper bound on minimum set cardinality, not a proof of minimum.
    out=D/"examples";out.mkdir(exist_ok=True)
    summaries={}
    for reason,(raw,ident,base,path,kind,o,source) in sorted(examples.items()):
        fn=ident+".txt"
        (out/fn).write_bytes(raw)
        summaries[reason]={"file":"examples/"+fn,"base":base,"place":path,"change":kind,"observer":o,"source":source}
    def flat(c):return {"/".join(k) if isinstance(k,tuple) else k:v for k,v in sorted(c.items())}
    s={"documents":docs,"distinct_sha256":len(distinct),"total_raw_bytes":size,"two_change_controls":multi,"schema_sensitive":schema,"base_counts":flat(bases),"kind_counts":flat(kinds),"answer_counts":flat(counts),"reason_count":len(examples),"example_files":len({v["file"] for v in summaries.values()}),"table_shards":table.i,"digest_shards":digests.i,"OPEN":opens,"representatives":summaries}
    (D/"SUMMARY.json").write_text(json.dumps(s,indent=2)+"\n")
    print(json.dumps({k:v for k,v in s.items() if k not in ("representatives","OPEN")},indent=2))
if __name__=="__main__":main()
