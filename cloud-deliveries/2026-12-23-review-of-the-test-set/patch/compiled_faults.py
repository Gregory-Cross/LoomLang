"""compiled_faults.py TREE MISSED_FAULTS SET WORK OUT : each compiled fault that the author's set missed, planted in TREE and met by the runner of SET with the new documents only."""
import concurrent.futures as cf,json,re,shutil,subprocess,sys
from pathlib import Path
tree,faults,suite,work,out=map(Path,sys.argv[1:6]); rows=[r for r in map(json.loads,open(faults)) if r["side"]=="compiled"]
new=[r["name"] for r in map(json.loads,open(suite/"expected.jsonl")) if r["source"].startswith("review of the test set")]
def one(r):
    d=work/r["id"].replace("/","-"); shutil.rmtree(d,ignore_errors=True); shutil.copytree(tree,d)
    for f,a,b in r["edits"]:
        p=d/"compiler/m2"/f; t=p.read_text(); assert t.count(a)==1,(r["id"],t.count(a)); p.write_text(t.replace(a,b))
    p=subprocess.run([sys.executable,"-B",suite/"run.py","compiled",d,"-","decided",*new],capture_output=True,text=True); shutil.rmtree(d)
    return dict(id=r["id"],title=r["title"],exit=p.returncode,seen=sorted(set(re.findall(r"^FAILED (\S+), ",p.stdout,re.M))))
rows.insert(0,dict(id="none",title="unchanged",side="compiled",edits=[]))
with cf.ThreadPoolExecutor(2) as x, open(out,"w") as g:
    for r in x.map(one,rows): g.write(json.dumps(r,ensure_ascii=False)+"\n"); g.flush()
