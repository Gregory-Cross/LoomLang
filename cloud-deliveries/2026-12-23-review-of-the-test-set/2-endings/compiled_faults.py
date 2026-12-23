# compiled_faults.py TREE SET SCRATCH NEWDOCS NEWANSWERS OUT : faults in a copy of the compiled side; the author's set, then the proposed documents
import json,os,re,shutil,subprocess,sys
C='machine/choices.py'; R='runtime/a1_runtime.c'; M='machine/a1_emit.py'
F=[('call-few','a call may have too few arguments',C,'len(item[2]) == len(definitions[item[1]]["parameters"]) > 0','0 < len(item[2]) <= len(definitions[item[1]]["parameters"])'),
 ('let-initializer','a let binder is in scope in its own initializer',C,'if item[0] == "let" and k else','if item[0] == "let" else'),
 ('shared-tuple','a tuple may name one site twice',C,'if item[0] == "prim" else below(item)):\n            binder','if item[0] in ("prim","tuple") else below(item)):\n            binder'),
 ('cause-branch-range','another word for branch-number-out-of-range',C,'yield from (arm("branch-number-out-of-range", k)','yield from (arm("case-number-out-of-range", k)'),
 ('cause-duplicate','another word for duplicate-choice-declaration',C,'("duplicate-choice-declaration", name in earlier)','("built-in-choice-redeclared", name in earlier)'),
 ('scope-word','any scope is accepted',M,'(c["export"],c["scope"])==("b","serial-root")','c["export"]=="b"'),
 ('cause-root-range','another word for root-case-number-out-of-range',R,'if (!note(r,c,i,kind,site,"root-case-number-out-of-range")) return false;','if (!note(r,c,i,kind,site,"case-number-out-of-range")) return false;')]
tree,suite,scratch,docs,answers,out=sys.argv[1:7]; here=os.path.dirname(os.path.abspath(__file__))
old={r['name']:r for r in map(json.loads,open(answers))}; rows=[]
for i,t,f,a,b in F:
    d=os.path.join(scratch,'c-'+i); shutil.rmtree(d,ignore_errors=True); shutil.copytree(tree,d); p=os.path.join(d,'compiler/m2',f); s=open(p).read()
    assert s.count(a)==1,(i,s.count(a)); open(p,'w').write(s.replace(a,b))
    x=subprocess.run([sys.executable,'-B',suite+'/run.py','compiled',d,'-','decided'],capture_output=True,text=True)
    q=subprocess.run([sys.executable,'-B',here+'/ask_compiled.py',d,docs,d+'/a.jsonl'],capture_output=True,text=True); assert q.returncode==0,q.stderr[-300:]
    seen=[r['name'] for r in map(json.loads,open(d+'/a.jsonl')) if r!=old[r['name']]]
    rows.append(dict(fault=i,title=t,set_exit=x.returncode,set_failed=sorted(set(re.findall(r'^FAILED (\S+), ',x.stdout,re.M))),new=seen)); print(rows[-1],flush=True); shutil.rmtree(d)
open(out,'w').write(''.join(json.dumps(r)+'\n' for r in rows))
