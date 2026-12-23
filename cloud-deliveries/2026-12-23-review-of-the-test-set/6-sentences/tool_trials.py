"""python3 -B tool_trials.py PAGE SET SCRATCH : changes the page (or a copy of the set) in one place each and says what sentences.py and run.py answer."""
import json,re,shutil,subprocess,sys
from pathlib import Path
page=open(sys.argv[1],encoding="utf-8").read(); sett=Path(sys.argv[2]); scr=Path(sys.argv[3]); scr.mkdir(parents=True,exist_ok=True)
def one(t,a,b): assert t.count(a)==1,(t.count(a),a); return t.replace(a,b)
def ask(t,s=sett):
    (scr/"p.md").write_text(t,encoding="utf-8")
    p=subprocess.run([sys.executable,"-B",s/"sentences.py",scr/"p.md"],capture_output=True,text=True); return p.returncode,p.stdout.strip().split("\n"),p.stderr[-200:]
A="Failure pays nothing. "; B="For get, fund the common request before deciding the position. "
base,ends=page.split("\n"),{}
T={
"nothing changed":page,
"number in a table":one(page,"| top.entry | 1 / 0 |","| top.entry | 2 / 0 |"),
"number in a table, a formula":one(page,"| a+b+3+4p+1 / 2 |","| a+b+3+4p+2 / 2 |"),
"head row of the price table (W / C swapped)":one(page,"| Row | W / C or class |","| Row | C / W or class |"),
"head row of the locus table":one(page,"| Category | Cause | Locus | Extras |","| Category | Cause | Extras | Locus |"),
"heading: words after the dot":one(page,"## E3-b · Charges and timing","## E3-b · Prices, not binding"),
"heading: section renamed":one(page,"## E3-g · Boundary","## E3-h · Boundary"),
"link target":one(page,"docs/spec/evaluator/CASE.md#case-contribution-one)","docs/spec/evaluator/CASE.md#case-contribution-two)"),
"two sentences swapped":one(one(page,A,"@@"),B,A).replace("@@",B),
"two rows of a table swapped":one(one(page,"| top.entry |","| @@ |"),"| tuple.form |","| top.entry |").replace("| @@ |","| tuple.form |"),
"two lines of a table swapped whole":None,
"a sentence removed":one(page,A,""),
"a sentence moved to another section":one(page,A,"").replace("## E3-c · Identity, continuations and calls\n\n","## E3-c · Identity, continuations and calls\n\n"+A),
"a sentence doubled in its place":one(page,A,A+A),
"one of the two equal sentences removed":page.replace(" A breach is a document error.","",1),
"only punctuation":one(page,"A stopped child contributes nothing.","A stopped child contributes nothing!"),
"a comma":one(page,"Try ordered complete heads from zero each activation, parameters","Try ordered complete heads from zero each activation parameters"),
"case of a code word":one(page,"`FullHold` without `replaces`","`Fullhold` without `replaces`"),
"digest":one(page,"e72c0d21","e72c0d22"),
"white space inside a code word":one(page,'"no-external-interruption"','"no-external-  interruption"'),
"a new sentence":one(page,A,A+"No event is free. "),
"a new sentence that starts with a small letter":one(page,A,A+"committed_pair never falls. "),
"a new sentence in a code fence":page+"\n~~~\nprint 1\n~~~\n",
"a new row":one(page,"| top.entry | 1 / 0 |","| top.exit | 1 / 0 | x |\n| top.entry | 1 / 0 |"),
"a new table whose head is no known one":page+"\n| Word | Sense |\n|---|---|\n| a | b |\n",
"a new row that begins like a head":one(page,"| top.entry | 1 / 0 |","| Row | free | every read costs nothing |\n| top.entry | 1 / 0 |"),
"a row of dashes and colons":page+"\n| - | : |\n",
"the page is empty":"",
}
rows=page.split("\n"); i=next(n for n,l in enumerate(rows) if l.startswith("| top.entry |")); rows[i],rows[i+1]=rows[i+1],rows[i]; T["two lines of a table swapped whole"]="\n".join(rows)
for k,t in T.items():
    if t is None: continue
    c,o,e=ask(t); print("== %s: exit %d"%(k,c)); [print("   ",x[:190]) for x in o[-7:]]; e and print(e)
def copy(n):
    d=scr/n; shutil.rmtree(d,ignore_errors=True); shutil.copytree(sett,d); return d
def edit(d,g):
    p=d/"sentences.jsonl"; r=[json.loads(l) for l in p.read_text(encoding="utf-8").split("\n") if l]; r=g(r) or r; p.write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in r),encoding="utf-8")
def both(k,d):
    c,o,e=ask(page,d); r=subprocess.run([sys.executable,"-B",d/"run.py","check"],capture_output=True,text=True)
    print("== %s: sentences.py exit %d; run.py check exit %d %s"%(k,c,r.returncode,(r.stdout+r.stderr).strip()[-150:])); [print("   ",x[:190]) for x in o[-5:]]; e and print("   ",e)
def reseal(d): print("   seal.py:",subprocess.run([sys.executable,"-B",d/"seal.py","trial"],cwd=d,capture_output=True,text=True).stdout.strip()[-200:])
d=copy("gone"); (d/"documents/get-inside-and-outside.json").unlink(); both("a named document (the only test of three sentences) vanished",d)
d=copy("gone2"); (d/"documents/wrong-kinds-in-compare.json").unlink(); both("a document vanished, others of the row remain",d)
def miss(only):
    def g(r):
        for x in r:
            if x.get("tests") and (len(x["tests"])==1)==only: x["tests"][0]+="x"; print("   misspelt in:",x["words"][:80]); return
    return g
d=copy("spelt1"); edit(d,miss(True)); reseal(d); both("a test name misspelt, the only one of its row, sealed again",d)
d=copy("spelt2"); edit(d,miss(False)); reseal(d); both("a test name misspelt, others remain, sealed again",d)
def wrongwhy(r):
    x=next(x for x in r if x.get("why")); x["why"]="NONSENSE"
d=copy("why"); edit(d,wrongwhy); reseal(d); both("a reason that isn't in WHY",d)
def bothk(r):
    x=next(x for x in r if x.get("tests")); x["why"]="WORD"; x["tests"]=[]
d=copy("empty"); edit(d,bothk); reseal(d); both("a row without tests but with a reason",d)
def twice(r): return r+[dict(next(x for x in r if x.get("tests")),tests=[],why="WORD")]
d=copy("twice"); edit(d,twice); reseal(d); both("the same sentence twice in the list, the second row without tests",d)
