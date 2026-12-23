# two sentences of the page change places, and one other sentence gets a new row
python3 - $E <<X
import sys; e=sys.argv[1]
p=e+"/EDITION.md"; t=open(p,encoding="utf-8").read()
x,y="A formation makes a new value","let bodies"
a="For less"
r=[l for l in t.split("\n") if l.startswith("| get.inside |")][0]; q=[l for l in t.split("\n") if l.startswith("| get.outside |")][0]
t=t.replace(r,"@@").replace(q,r).replace("@@",q)
a="It has no member \x60format\x60."; b="It never has a member \x60format\x60."; open(p,"w",encoding="utf-8").write(t.replace(a,b))
q=e+"/tests/sentences.jsonl"; s=open(q,encoding="utf-8").read(); open(q,"w",encoding="utf-8").write(s.replace(a,b))
X
git commit -qam x; C=HEAD
