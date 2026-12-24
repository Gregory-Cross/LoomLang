"""rows.pkl + judged.json -> e3_gaps.json of the clone"""
import base64,hashlib,json,lzma,os,pickle,sys
S=os.environ["S"]; D=os.environ["D"]; sys.path.insert(0,D+"/tools"); import build
EV=S+"/e3/ev/evaluator"; O=("ordinary","linked-exact"); sha=lambda t:hashlib.sha256(t.encode()).hexdigest()
rows=pickle.load(open(S+"/e3/rows.pkl","rb")); judged={(n,o):v for n,o,v in json.load(open(S+"/e3/judged.json"))}
OWN={"levels-65":["f","k",63]}; out=[]; rec=[]
dump=lambda o:json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(",",":"))
for n,why,want,line,got,_ in rows:
    r={"why":why,"start":json.loads(line)}; assert dump(r["start"]).encode()+b"\n"==line
    for o in O: r[o]=[got[o][0],sha(got[o][1])]
    v=[judged[n,o] for o in O]
    r["sources"]=[w for w in ("writer","ev4","rust","hand") if all(x.get(w)=="same" for x in v)]
    if max(len(got[o][1]) for o in O)>200000: r["long"]=True
    else: rec+=[[n,o,got[o][1]] for o in O]
    if n in OWN:
        d=json.loads(line); s=d["context"]["schedule"]=dict(selection=OWN[n],after="hold",cause="stack guard"); w={"call":OWN[n],"exit":0,"words":""}
        for o in O:
            c,t,_=build.run(EV,d,o); assert c==0 and '"schedule":'+dump(s) in t; w[o]=sha(t.replace('"schedule":'+dump(s),'"schedule":"no-external-interruption"'))
        r["own"]=w
    out.append(r)
packed=base64.b64encode(lzma.compress(json.dumps(rec,ensure_ascii=False).encode(),preset=9|lzma.PRESET_EXTREME)).decode()
text='{"rows":[\n'+",\n".join(json.dumps(r,ensure_ascii=False,separators=(",",":")) for r in out)+'\n],\n"records":"'+packed+'"}\n'
p=S+"/e3/main/compiler/m2/development/e3_gaps.json"; open(p,"w",encoding="utf-8",newline="\n").write(text); print(len(out),len(text),len(packed),{tuple(r["sources"]) for r in out},[r["start"]["start"] for r in out if r.get("long")])
