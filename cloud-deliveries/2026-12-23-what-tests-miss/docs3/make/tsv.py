"""results/e3-gaps.tsv: document, fault, seen to fail, how many documents of the frozen set see that fault"""
import collections,json,os,pickle,re,sys; S,D=os.environ["S"],os.environ["D"]; sys.path.insert(0,D+"/tools")
import lab
rows=pickle.load(open(S+"/e3/rows.pkl","rb")); by=collections.defaultdict(list); names=[r[0] for r in rows]
def add(n,f,yes,old): by[n].append((old,f,yes))
for src,l in [(s,l) for s in ("facts2.txt","facts3.txt") for l in open(S+"/e3/"+s)]:
    p=l.rstrip("\n").split(" | ")
    if len(p)<5 or p[0]=="--": continue
    a=int(re.match(r"A (\d+) of",p[2])[1])
    for x in p[4][5:].split("; "):
        n=x.split(": ")[0]
        if n in names and (n=='sample-of-the-second-visit')==(src=='facts3.txt'): add(n,f"runtime {p[0]}: {p[1]}","yes",a)
add("levels-65","runtime K5: no test of the depth (seen by the kept test: a match where its own stop is due)","yes",0)
spoil=dict((r[0],r) for r in (l.rstrip("\n").split("\t") for l in open(S+"/e3/fail.tsv")))
for n,r in spoil.items(): add(n,"evaluator, the visit one too high in a line with "+r[1].replace('"',"'"),r[2],int(r[3]))
L=str(lab.WORK/"laid-e3/list")
def planted(n,file,old,new,nth=None):
    ev,why=lab.build(S+"/e3/plantev",[lab.replaced(file,old,new,nth)]); assert ev,why
    line,got=next((r[3],r[4]) for r in rows if r[0]==n)
    add(n,f"evaluator, {file}: `{old}` -> `{new}`","yes" if any(lab.run(ev,line,o)[:2]!=(got[o][0],got[o][1].encode()) for o in got) else "NO",len(lab.seen_by(ev,L)))
planted("stored-case-number-equals-its-count","program.ml","let range = Nat.compare alternative count >= 0 in","let range = Nat.compare alternative count > 0 in")
planted("utf8-edges","json_in.ml","lead = 0xf0","not (lead = 0xf0)")
out=["document\tplanted fault\tseen to fail\tdocuments of the frozen set that see it (of 262 with a compiled program for the runtime, of 434 for the evaluator)"]; bad=[]; zero=0
for n in names:
    c=sorted(x for x in by[n] if x[2]=="yes")
    if not c: bad.append(n); out.append(f"{n}\t-\tNO\t-"); continue
    zero+=c[0][0]==0
    keep=c[:1]+[x for x in c[1:] if x[0]<=3][:3]      # the rarest, and up to three more that at most three frozen documents see
    ev=[x for x in c if x[1].startswith("evaluator") and x not in keep][:1]
    out+=[f"{n}\t{f}\t{y}\t{o}" for o,f,y in keep+ev]
open(D+"/results/e3-gaps.tsv","w",encoding="utf-8").write("\n".join(out)+"\n"); print(len(names),"documents;",len(bad),"not seen",bad,"; with a fault that no frozen document sees:",zero,"; NO rows",[n for n in by for x in by[n] if x[2]!="yes"])
