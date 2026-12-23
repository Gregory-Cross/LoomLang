"""Every relative link and heading link of the changed pages resolves. usage: links.py REPO"""
import re,sys,pathlib
R=pathlib.Path(sys.argv[1]).resolve(); n=0; bad=[]
def slugs(p):
    out={};
    for h in re.findall(r"^#+ (.*)$",re.sub(r"```.*?```","",p.read_text(),flags=re.S),re.M):
        h=re.sub(r"\[([^]]*)\]\([^)]*\)",r"\1",h); s=re.sub(r"[^\w\- ]","",h.lower()).replace(" ","-"); k=out.get(s,0); out[s]=k+1
        if k: out[f"{s}-{k}"]=1
    return out
for f in ["README.md","docs/about/HOW-IT-WAS-BUILT.md","docs/about/WHERE-TO-PICK-UP.md","docs/about/DESIGN-EXPLAINED.md","reference/ocaml/README.md",*[str(p.relative_to(R)) for p in (R/"docs/start").glob("*.md")]]:
    p=R/f
    for t in re.findall(r"\]\(([^)\s]+)\)",re.sub(r"```.*?```","",p.read_text(),flags=re.S)):
        if t.startswith("http"): continue
        n+=1; a,_,b=t.partition("#"); q=(p.parent/a).resolve() if a else p
        if not q.exists() or (b and q.suffix==".md" and b not in slugs(q)): bad.append((f,t))
print(n,"links;","broken:",bad)
