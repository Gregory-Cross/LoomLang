"""python3 -B splitter.py PAGE SET : an own splitter, compared with sentences.jsonl.
Ends a sentence at . ! ? (also before a closing bracket or quote) followed by white space, unless the next word is a small letter that isn't
marked as code; keeps heads of tables and headings; compares letter by letter, so nothing of the page can be lost unseen."""
import json,re,sys
page=open(sys.argv[1],encoding="utf-8").read(); rows=[json.loads(l) for l in open(sys.argv[2]+"/sentences.jsonl",encoding="utf-8")]
norm=lambda t:" ".join(re.sub(r"\]\([^)]*\)","]",t).split())
have={(r["section"],r["words"]) for r in rows}
sec,mine,rest="top",[],[]
for no,line in enumerate(page.split("\n"),1):
    t=line.strip()
    if not t: continue
    if t[0]=="#": sec=t.lstrip("# ").split(" · ")[0]; rest.append((no,"heading",t)); continue
    if t[0]=="|":
        if set(t)<=set("|-: "): continue
        if (sec,norm(t)) in have: mine.append((no,sec,norm(t)))
        else: rest.append((no,"table row",t))
        continue
    t=re.sub(r"^>\s*","",t)
    for p in re.split(r"(?<=[.!?])[\"”)\]*`]*\s+(?=[^a-z])",t): mine.append((no,sec,norm(p)))
exact=[m for m in mine if (m[1],m[2]) in have]
print(len(rows),"rows;",len(mine),"own sentences,",len(set((s,w) for _,s,w in mine)),"different,",len(exact),"stand as a row of their own")
print("-- own sentences that are only a part of a row (row holds several sentences), or are in no row:")
for no,s,w in mine:
    if (s,w) in have: continue
    inside=[r for r in rows if r["section"]==s and w in r["words"]]
    print(no,s,"|",w[:150],"|","PART OF" if inside else "NOWHERE", (inside[0].get("tests") or inside[0].get("why")) if inside else "")
print("-- lines that are no sentence:"); [print(*x) for x in rest]
# rows not on the page
text={}
for no,line in enumerate(page.split("\n"),1):
    t=line.strip()
    if t[:1]=="#": sec=t.lstrip("# ").split(" · ")[0]
    else: text[sec]=text.get(sec,"")+"\n"+norm(re.sub(r"^>\s*","",t))
print("-- rows whose words don't stand in their section:",[r["words"] for r in rows if r["words"] not in text.get(r["section"],"")])
# letters: strike every row's words from its section; what is left is unbound text
for s,t in text.items():
    for w in sorted((r["words"] for r in rows if r["section"]==s),key=len,reverse=True): t=t.replace(w,"")
    left=t.split("\n"); left=[x.strip() for x in left if x.strip()]
    print("-- left over in",s,":",left)
import collections
c=collections.Counter((s,w) for _,s,w in mine); print("-- twice in one section:",[k for k,n in c.items() if n>1])
