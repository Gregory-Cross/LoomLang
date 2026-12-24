"""list_logic.py FOLDER_E3: runs checks/fingerprints.py against a stand-in for `lake` that answers from a small table. It tries the Python half alone:
which changes of list, audit, version and answer end in exit 1. Lean isn't run, so Fingerprint.lean isn't tried here."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
TOOL=Path(sys.argv[1]).resolve()/"checks/fingerprints.py"
LAKE='''#!/usr/bin/env python3
import json,os,sys
a=sys.argv[1:]
if a[0]=="build": sys.exit(int(os.environ.get("NOBUILD","0")))
D=json.loads(os.environ["DECLS"]); roots=a[a.index("--run")+3:]; todo=list(roots)
for n in roots:
    if n not in D or not D[n].get("thm",True): print("no theorem "+n,file=sys.stderr); sys.exit(1)
seen=set()
while todo:
    n=todo.pop()
    if n in seen: continue
    seen.add(n); print(json.dumps(["K"+n,n,n.startswith("P."),D[n]["text"],["K"+u for u in D[n]["under"]]])); todo+=D[n]["under"]
    if os.environ.get("BREAK")==n: sys.exit(1)
'''
BASE={"P.one":dict(text="s1",under=["P.a","core"]),"P.two":dict(text="s2",under=["P.b"]),"P.three":dict(text="s3",under=["P.b"]),"P.a":dict(text="a",under=["P.c"],thm=False),"P.b":dict(text="b",under=["core"],thm=False),"P.c":dict(text="c",under=[],thm=False),"core":dict(text="k",under=[],thm=False)}
def play(change=lambda s:None):
    with tempfile.TemporaryDirectory() as t:
        t=Path(t); (t/"bin").mkdir(); (t/"checks").mkdir(); l=t/"bin/lake"; l.write_text(LAKE); l.chmod(0o755); (t/"LoomE3.lean").write_text("")
        s=dict(decls=json.loads(json.dumps(BASE)),audit=["P.one","P.two"],env={},toolchain="lean-1",rows=["P.one","P.two","P.three"],edit=lambda x:x)
        def run(*a):
            (t/"lean-toolchain").write_text(s["toolchain"]+"\n"); (t/"checks/Audit.lean").write_text("def named : List Name := ["+", ".join("`"+n for n in s["audit"])+"]\n")
            p=subprocess.run([sys.executable,"-B",str(TOOL),*a],cwd=t,capture_output=True,text=True,env={**os.environ,"PATH":f"{t}/bin:"+os.environ["PATH"],"DECLS":json.dumps(s["decls"]),**s["env"]}); return p.returncode,(p.stdout+p.stderr).strip()
        f=t/"checks/fingerprints.txt"; f.write_text("lean-1\n"+"\n".join(s["rows"])+"\n"); assert run("--write")[0]==0
        change(s); f.write_text(s["edit"](f.read_text())); return run()
def row(name): return lambda s:s.update(edit=lambda x:"".join(l+"\n" for l in x.splitlines() if not l.startswith(name)))
CASES=[("nothing",0,lambda s:None),("a definition two steps down changes",1,lambda s:s["decls"]["P.c"].update(text="C")),("a statement changes",1,lambda s:s["decls"]["P.two"].update(text="S")),
 ("one definition more under a theorem",1,lambda s:s["decls"]["P.b"]["under"].append("P.c")),("a listed theorem is gone",1,lambda s:s["decls"].pop("P.three")),
 ("a listed theorem is a definition now",1,lambda s:s["decls"]["P.three"].update(thm=False)),("renamed, audit too",1,lambda s:(s["decls"].update({"P.uno":s["decls"].pop("P.one")}),s.update(audit=["P.uno","P.two"]))),
 ("one more theorem in the audit",1,lambda s:(s["decls"].update({"P.four":dict(text="4",under=[])}),s["audit"].append("P.four"))),("another version of Lean",1,lambda s:s.update(toolchain="lean-2")),
 ("the build fails",1,lambda s:s["env"].update(NOBUILD="1")),("the program stops halfway",1,lambda s:s["env"].update(BREAK="P.b")),("a row without its number",1,lambda s:s.update(edit=lambda x:x.replace(x.splitlines()[3],"P.two"))),
 ("row of an audited theorem gone",1,row("P.one")),("row gone of a theorem that only the list has",0,row("P.three")),("one more theorem that neither names",0,lambda s:s["decls"].update({"P.four":dict(text="4",under=[])}))]
bad=0
for what,want,change in CASES:
    code,out=play(change); bad+=code!=want; print("ok " if code==want else "BAD",f"exit {code}",what,"|",out.replace("\n"," / ")[:200])
sys.exit(bool(bad))
