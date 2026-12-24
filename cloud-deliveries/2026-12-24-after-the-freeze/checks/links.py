import re,sys,pathlib,subprocess,unicodedata
R=pathlib.Path(sys.argv[1]); bad=n=0
def slug(h):
    h=re.sub(r"`|\*|\[([^\]]*)\]\([^)]*\)",lambda m:m[1] or "",h.strip().lower()); return re.sub(r"[^\w\- ]","",h).replace(" ","-")
for f in subprocess.run(["git","ls-files","*.md"],cwd=R,capture_output=True,text=True).stdout.split("\n"):
    if not f or not re.match(r"README|docs/start|examples|reference/lean|docs/spec/README|compiler/README|reference/ocaml/README",f): continue
    t=(R/f).read_text(encoding="utf-8")
    for l in re.findall(r"\]\(((?!https?:|mailto:)[^)\s]+)\)",re.sub(r"```.*?```","",t,flags=re.S)):
        p,_,a=l.partition("#"); q=(R/f).parent/p if p else R/f; n+=1
        if not q.exists(): bad+=1; print("dead",f,l)
        elif a and q.suffix==".md" and a not in [slug(h) for h in re.findall(r"(?m)^#+ (.*)$",q.read_text(encoding="utf-8"))]: bad+=1; print("no place",f,l)
print(n,"links",bad,"bad")
