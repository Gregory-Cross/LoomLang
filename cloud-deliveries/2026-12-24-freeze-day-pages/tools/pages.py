"""The other claims of patch 01: messages, links, bytes of a line. usage: pages.py EVALUATOR REPO"""
import json,re,subprocess,sys,glob,os
from pathlib import Path
EV,R=sys.argv[1:3]
def ask(d,obs="ordinary"):
    t=json.dumps(d).encode(); r=subprocess.run([EV,d["batch"]+"/"+d["start"],obs,"program-stdin",str(len(t))],input=t,capture_output=True); return r
def first(**k):
    d=json.load(open(R+"/docs/start/first.json"))
    p=k.get("profile","a3b-pair")
    if p is None: del d["context"]["descriptors"]["profile"]
    else: d["context"]["descriptors"]["profile"]=p
    s=d["program"]["definitions"]["main"]["sites"]
    if "op" in k: s["sum"][1]=k["op"]
    if "site" in k: s["sum"]=k["site"]
    d["grant"]={"W":9999,"C":999}
    return d
for what,k in {"mul under edition 3":dict(op="mul"),"mul under a3a":dict(op="mul",profile="a3a-pair"),"misspelt under edition 4":dict(op="mull",profile="a4-pair"),"misspelt under edition 3":dict(op="mull"),"mul under edition 4":dict(op="mul",profile="a4-pair"),
  "no profile, add":dict(profile=None),"no profile, mul":dict(op="mul",profile=None),"empty profile, mul":dict(op="mul",profile=""),"empty profile, divmod":dict(op="divmod",profile=""),"empty profile, add":dict(profile=""),"a4-pari, mul":dict(op="mul",profile="a4-pari"),"a4_pair, add":dict(profile="a4_pair"),"mul as a site form, edition 4":dict(site=["mul",["left","right"]],profile="a4-pair"),
  "case_of a3a":dict(profile="a3a-pair",site=["case_of","left","option",[[0,"right"]],None]),"case_of operand a4":dict(profile="a4-pair",site=["case_of","left","option",[],"right"])}.items():
    r=ask(first(**k)); print(f"{what:32} exit {r.returncode} {(r.stderr.decode().strip() or r.stdout.splitlines()[-1].decode())[:230]}")
print("bytes for a line, lines at 64,000,000")
for f in sorted(glob.glob(R+"/docs/start/loops/*.json"))+[R+"/docs/start/"+x for x in("first.json","sum-4.json","times.json","no-solution.json")]:
    r=ask(json.load(open(f))); n=r.stdout.count(b"\n"); print(f"  {os.path.basename(f):18} {n:6} lines {len(r.stdout)/n:7.0f} bytes each  {int(64e6*n/len(r.stdout)):6}")
bad=0;n=0
slug=lambda h: re.sub(r"[^\w\- ]","",re.sub(r"`","",h).lower()).replace(" ","-")
def anchors(p): return {slug(x) for x in re.findall(r"^#+ (.*)$",Path(p).read_text(),re.M)}
for p in ["README.md","examples/README.md",*(str(x.relative_to(R)) for x in Path(R).glob("docs/start/*.md")),*(str(x.relative_to(R)) for x in Path(R).glob("examples/*/README.md"))]:
    for l in re.findall(r"\]\(([^)\s]+)\)",Path(R,p).read_text()):
        if l.startswith("http"): continue
        a,_,h=l.partition("#"); t=(Path(R,p).parent/a).resolve() if a else Path(R,p); n+=1
        if not t.exists() or h and h not in anchors(t): bad+=1; print("  dead:",p,l)
print(n,"links,",bad,"dead")
