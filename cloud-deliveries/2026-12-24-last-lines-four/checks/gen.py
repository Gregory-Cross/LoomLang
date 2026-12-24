"""gen.py TREE FORE EV : generated files made again, not read. Prints one line for each."""
import sys,json,lzma,hashlib,subprocess,collections,re,csv
from concurrent.futures import ThreadPoolExecutor
T,B,EV=sys.argv[1:4]; A=T+"/compiler/m2/editions/E4/tests/"; O=B+"/compiler/m2/editions/E4/tests/"; h=lambda b:hashlib.sha256(b).hexdigest()
docs=open(A+"starts.jsonl","rb").read().split(b"\n")[:-1]; old=open(O+"starts.jsonl","rb").read().split(b"\n")[:-1]
print("starts.jsonl: the first",len(old),"documents byte for byte those of the forerunner:",docs[:len(old)]==old)
rec=[json.loads(x) for x in lzma.open(A+"records.jsonl.xz","rt",encoding="utf-8",newline="\n")]; have={(n,o):t.encode() for n,o,t in rec}
orec=[json.loads(x) for x in lzma.open(O+"records.jsonl.xz","rt",encoding="utf-8",newline="\n")]; print("records: the old ones unchanged:",all(have.get((n,o))==t.encode() for n,o,t in orec),len(orec),"of",len(rec))
ex={tuple(l.split("\t")[:2]):l.split("\t")[2:] for l in open(A+"expected.tsv",encoding="utf-8").read().split("\n")[1:] if l}; oex=open(O+"expected.tsv",encoding="utf-8").read().split("\n"); nex=set(open(A+"expected.tsv",encoding="utf-8").read().split("\n")); print("expected.tsv: old lines kept:",all(l in nex for l in oex))
def name(d): return re.findall(rb'"start"\s*:\s*"([^"]*)"',d)[-1].decode()
def batch(d): return re.findall(rb'"batch"\s*:\s*"([^"]*)"',d)[-1].decode()
def run(j):
    d,o=j; b=d+b"\n"
    try: k=json.loads(d); k=str(k["batch"])+"/"+str(k["start"])
    except Exception: k="B/"+name(d)
    p=subprocess.run([EV,k,o,"program-stdin",str(len(b))],input=b,capture_output=True); return name(d),o,p.returncode,p.stdout
bad=0
with ThreadPoolExecutor(3) as x:
    for n,o,c,out in x.map(run,[(d,o) for d in docs for o in ("ordinary","linked-exact")]):
        e=ex[n,o]
        if [str(c),str(len(out)),h(out)]!=e[:3] and not(c==2 and e[0]=="2" and not out): bad+=1; print("DIFF",n,o,c,e)
        if (n,o) in have and have[n,o]!=out: bad+=1; print("RECORD",n,o)
print("expected.tsv and records made again by the evaluator:",len(ex),"rows,",bad,"differences")
for l in open(A+"SHA256SUMS").read().split("\n"):
    if l:
        s,f=l.split(None,1); assert h(open(A+f.strip("* "),"rb").read())==s,f
print("SHA256SUMS: right")
r=[l.split("\t") for l in open(A+"SET.tsv",encoding="utf-8").read().split("\n")[1:] if l]; k=[l.split("\t") for l in open(A+"KEYS.tsv",encoding="utf-8").read().split("\n")[1:] if l]
print("SET:",len(r),"small",sum(x[1]=="small" for x in r),"keys",len({y for x in k for y in x[1].split()}),"count column right:",all(int(a[6])==len(b[1].split()) and a[0]==b[0] and a[3] in b[1].split() for a,b in zip(r,k)))
