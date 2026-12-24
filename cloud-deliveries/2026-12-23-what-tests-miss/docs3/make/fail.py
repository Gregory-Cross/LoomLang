"""rows_fail.py's fault for the evaluator of main and edition 3's sets: in a line of one shape (event, end, row) the visit is one too high."""
import json,os,sys,pickle; S,D=os.environ["S"],os.environ["D"]; sys.path.insert(0,D+"/tools")
import lab,rows_fail
ev,why=lab.build(S+"/e3/spoilev",[lab.replaced("program.ml","let serialize buffer record =\n",rows_fail.FAULT+"let serialize buffer record =\n  let record = spoil record in\n"),
    lab.replaced("program.ml","let emit out record =\n","let emit out record =\n  let record = spoil record in\n")])
if not ev: sys.exit(why)
old={}; L=str(lab.WORK/"laid-e3/list"); assert not lab.seen_by(ev,L)
T=S+"/e3/fail.tsv"; have=[l.rstrip("\n").split("\t") for l in open(T)] if os.path.exists(T) else []; old={r[1]:int(r[3]) for r in have}; have={r[0] for r in have}; out=open(T,"a")
for n,why,want,line,got,_ in pickle.load(open(S+"/e3/rows.pkl","rb")):
    if n in have: continue
    ls=[x for x in got["ordinary"][1].split("\n") if '"kind":"private-event"' in x]
    if not ls: print("no event",n); continue
    os.environ["LOOM_FAULT"]=f=rows_fail.shape(ls[-1]); bad=[o for o in lab.OBS if lab.run(ev,line,o)[1].decode()!=got[o][1]]
    if f not in old: old[f]=len(lab.seen_by(ev,L))
    out.write("\t".join((n,f,"yes" if len(bad)==2 else "NO",str(old[f])))+"\n"); out.flush()
