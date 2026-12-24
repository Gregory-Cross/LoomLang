"""names.py TREE FORE : names, sections and digests of the set"""
import json,re,sys,hashlib,collections
A,B=(p+"/compiler/m2/editions/E4/tests/" for p in sys.argv[1:3]); P=sys.argv[1]+"/compiler/m2/editions/"
rows=lambda f:[l.split("\t") for l in open(f,encoding="utf-8",newline="\n").read().split("\n")[1:] if l]
new,old=rows(A+"SET.tsv"),rows(B+"SET.tsv"); on={r[0] for r in old}; n=[r[0] for r in new]
print(len(n),"names,",len(set(n)),"distinct,",len({x.lower() for x in n}),"without regard to capitals; longest",max(map(len,n)),max(n,key=len))
print("not [a-z0-9-]:",[x for x in n if not re.fullmatch("[A-Za-z0-9-]+",x)])
docs=open(A+"starts.jsonl","rb").read().split(b"\n")[:-1]; k=[]
for d,r in zip(docs,new):
    assert hashlib.sha256(d).hexdigest() in r or hashlib.sha256(d+b"\n").hexdigest() in r, r[0]
    m=re.findall(rb'"start"\s*:\s*"([^"]*)"',d); k.append(m[-1].decode() if m else None)
print("SET and starts in the same order, digests right:",len(docs)==len(new)); print("documents equal but for their name:",len(docs)-len({re.sub(rb'"start"\s*:\s*"[^"]*"',b"",d) for d in docs})); print("name in the document other than in SET:",[(a,b) for a,b in zip(k,n) if a!=b][:9])
print("old rows unchanged:",new[:len(old)]==old or [x for x in old if x not in new][:3])
heads={"E3":[],"E4":[],"MEMBERS":open(P+"E4/MEMBERS.md",encoding="utf-8").read()}
sec=collections.Counter(r[4] for r in new if r[0] not in on); print(*sec.items(),sep="\n")
E3=open(P+"E3/EDITION.md",encoding="utf-8").read(); E4=open(P+"E4/EDITION.md",encoding="utf-8").read(); M=heads["MEMBERS"]
for s in sorted({r[4] for r in new}):
    a,b=s.split(", ",1); t={"E3":E3,"E4":E4,"ME":M}[a[:2]]
    if not (re.search(r"^## "+a+r".*"+re.escape(b),t,re.M) or "**"+b in t or re.search(r"^#+ .*"+re.escape(b),t,re.M) or b in t): print("NO SUCH HEADING",s)
table=set(re.findall(r"`([a-z]+\.[a-z-]+)`",E4[E4.index("| Row | When"):E4.index("For a wrong kind, w")]))
print("rows of the E4 table",len(table)); c=collections.Counter()
for r in new:
    if r[0].startswith("row-"):
        fact=r[5].split(" is ")[0].split()[0]; c[(r[4],"in the table" if fact in table else "row of E3-b",r[0].rsplit("-",1)[1])]+=1
for x in sorted(c.items()): print(x)
