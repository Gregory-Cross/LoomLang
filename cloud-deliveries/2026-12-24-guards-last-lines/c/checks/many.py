"""c_many.py CHECKER_DIR K/N SECONDS: changes of several words at once, as text only. Every word of the text (numbers, names) put for another one, or the two exchanged,
(a) in the whole text, (b) in the functions alone, (c) in the drivers alone, (d) in one body alone; then random sets of 2 to 4 changed words in drivers, hand-overs and rows of calls. Prints each yes."""
import random,re,sys,time
sys.argv,ARGS=[sys.argv[0],sys.argv[1],"0/1"],sys.argv
import tokens as c
from tokens import checker,cutter
k,n=map(int,ARGS[2].split("/")); end=time.time()+float(ARGS[3]); random.seed(k); count={}
def judge(name,new,text,d,right,what):
    count[name]=count.get(name,0)+1
    if new==text: return
    m,_=checker.relation(new,d)
    if m is not None:
        ok,r=checker.examine(new,d); print(name,"RECORD" if ok else "STATIC ONLY","same" if r==right else "OTHER",what,flush=True)
names=["pass-on","widens","entry-in-it","by-rules","waits","op-shl","op-divmod"]
jobs=[]
for name in names:
    d=c.STARTS[name]; text=c.emit(d); ok,right=checker.examine(text,d); assert ok
    s=text.decode(); lines=s.split("\n"); at=next(i for i,l in enumerate(lines) if l.startswith("static const image"))
    parts={"all":(0,len(lines)),"functions":(at+1,len(lines))}; i=at
    while i<len(lines):
        l=lines[i]
        if l.startswith("static ") and l.endswith("{"):
            j=next(q for q in range(i,len(lines)) if lines[q].rstrip().endswith("}") and (lines[q] in ("}","return true; }"))); parts[l.split("(run")[0].split()[-1]]=(i,j+1); i=j
        i+=1
    jobs.append((name,d,text,right,lines,parts))
W=re.compile(r'"[^"]*"|\w+')
pairs=[]
for job in jobs:
    name,d,text,right,lines,parts=job
    for part,(a,b) in parts.items():
        ws=list(dict.fromkeys(w for w in W.findall("\n".join(lines[a:b])) if w[0].isdigit() or re.match(r"definition_|group_|args_|formals_|a1_|MUL|SHL|DIVMOD|CALL",w)))
        for i,x in enumerate(ws):
            for y in ws[i+1:]: pairs.append((job,part,x,y))
random.Random(1).shuffle(pairs); done=0
for job,part,x,y in pairs[k::n]:
    if time.time()>end*1-(float(ARGS[3])*.3): break
    done+=1
    name,d,text,right,lines,parts=job; a,b=parts[part]; seg="\n".join(lines[a:b])
    for what,f in (("exchanged",lambda m:y if m[0]==x else x if m[0]==y else m[0]),(f"put for it",lambda m:y if m[0]==x else m[0])):
        judge(name,"\n".join([*lines[:a],W.sub(f,seg),*lines[b:]]).encode(),text,d,right,f"{part}: {x} {y} {what}")
print("## pairs",done,"of",len(pairs[k::n]))
while time.time()<end:
    name,d,text,right,lines,parts=random.choice(jobs[:5]); a=parts["functions"][0]
    pool=[i for i,l in enumerate(lines) if re.search(r"group_|a1_hand|a1_tail|a1_carry|r->handed|,CALL,|cell pass|a1_receive|a1_close|args_|formals_",l)]
    new=list(lines); said=[]
    for _ in range(random.randint(2,4)):
        i=random.choice(pool); ws=list(W.finditer(new[i])); w=random.choice(ws); same=[z for l in random.sample(pool,4) for z in W.findall(lines[l]) if z[0].isdigit()==w[0][0].isdigit()] or ["0"]
        y=random.choice(same); new[i]=new[i][:w.start()]+y+new[i][w.end():]; said.append((i,w[0],y))
    judge(name,"\n".join(new).encode(),text,d,right,str(said))
print("##",count)
