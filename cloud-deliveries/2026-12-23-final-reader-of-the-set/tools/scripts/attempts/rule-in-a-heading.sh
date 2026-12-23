# the page has a new rule in the words of a heading, and one sentence with a new row, so that CAREFUL is not said
python3 - $E <<X
import sys,json; e=sys.argv[1]
p=e+"/EDITION.md"; t=open(p,encoding="utf-8").read()
assert "## E3-b · Charges and timing\n" in t
t=t.replace("## E3-b · Charges and timing\n","## E3-b · Charges and timing. A literal costs nothing\n")
a="It has no member \x60format\x60."; assert t.count(a)==1; b="It never has a member \x60format\x60."; open(p,"w",encoding="utf-8").write(t.replace(a,b))
q=e+"/tests/sentences.jsonl"; s=open(q,encoding="utf-8").read(); assert s.count(a)==1; open(q,"w",encoding="utf-8").write(s.replace(a,b))
X
git commit -qam x; C=HEAD
