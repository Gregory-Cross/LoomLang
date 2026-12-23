"""diffs.py DOCS.jsonl BASE.json TEXTS.json... : lines that differ from the base's text, by kind; and hash of all texts."""
import sys,json,difflib,collections,hashlib,re
docs=[json.loads(l) for l in open(sys.argv[1])];base=json.load(open(sys.argv[2]))
def split(line):
    out=[];cur="";q=False;esc=False;dep=0
    for c in line:
        if q:
            cur+=c
            if esc:esc=False
            elif c=="\\":esc=True
            elif c=='"':q=False
            continue
        if c=='"':q=True
        if c=="{":dep+=1
        if c=="}":dep-=1
        if c=="," and dep==0:out.append(cur);cur=""
        else:cur+=c
    return out+[cur]
def kind(l):
    if re.match(r'\{"n\d+","d\.|\{"entry",',l):return "node row"
    if l.startswith("static const image"):return "image"
    if l.startswith("static const"):return "table "+re.sub(r"\d+","#",l.split("=")[0])
    if re.match(r"#include|ticket |uint64_t|cell loom|argument_set|open_sub",l):return "header"
    if "return read?" in l or "full destination" in l or l.startswith("const char *a1"):return "diagnostics"
    return "body"
for f in sys.argv[3:]:
    c=collections.Counter();ex={};h=hashlib.sha256();same=0
    for r,b in zip(json.load(open(f)),base,strict=True):
        if "production" not in r:continue
        x,y=r["production"],b["production"];h.update(x.encode());same+=x==y
        x,y=x.splitlines(),y.splitlines();seen=set()
        for tag,i,j,k,l in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes():
            if tag=="equal":continue
            for n in range(max(j-i,l-k)):
                p=x[i+n] if i+n<j else None;q=y[k+n] if k+n<l else None
                key=(kind(p or q),"-" if p is None else "extra" if q is None else "")
                if p and q and kind(p)==kind(q) and kind(p) in("node row","image"):
                    P=split(p[p.index("{")+1:p.rindex("}")]);Q=split(q[q.index("{")+1:q.rindex("}")])
                    key=(kind(p),f"{len(P)} for {len(Q)} columns", "prefix equal" if P==Q[:len(P)] else "first differing column %d"%next((t for t,(u,v) in enumerate(zip(P,Q)) if u!=v),-1))
                seen.add(key);ex.setdefault(key,(p,q))
        c.update(seen)
    print("##",f,"flags",r.get("production_flags"),"base",base[-1]["production_flags"],"same",same,h.hexdigest()[:12])
    for k,v in c.most_common():print("  ",v,k,"\n       old",(ex[k][0] or "")[:400],"\n       new",(ex[k][1] or "")[:400])
