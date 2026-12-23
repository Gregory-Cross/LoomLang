"""reader.py TREE WORK PATCHES: is each of 4-nesting and 6-tests needed? Three faults against the tests with and without 6-tests; the time of a deep run of nested lets with and without 4-nesting; the kept tests with 7-one-thousand."""
import json,os,shutil,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
T,W,P=Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve(); W.mkdir(); ig=shutil.ignore_patterns(".git","playground","docs","reference","examples")
def tree(name,*back):
    r=W/name; shutil.copytree(T,r,ignore=ig)
    for how,p in back: subprocess.run(["patch","-p1","-s","-d",str(r),*how,"-i",str(P/p)],check=True)
    return r
def test(r,t,w,*a):
    env=dict(os.environ,LOOM_TREE=str(r),LOOM_WORK=str(W/w)); (W/w).mkdir()
    p=subprocess.run([sys.executable,"-B",os.environ["BOTH"]+"/on_linux.py",f"{r}/compiler/m2/development/{t}",str(W/w/"out"),*a],env=env,capture_output=True,text=True)
    try: f=json.loads(p.stdout)["failed"]; f=[str(x.get("case",x) if isinstance(x,dict) else x)[:70] for x in f]
    except Exception: f=(p.stderr.strip().splitlines() or ["?"])[-1][:100]
    return p.returncode,f
FAULTS=[("the computation ends when the root's sum stands still","compiler/m2/machine/a1_bundle.py",'if longer==total or longer["root"]>room','if longer["root"]==total["root"] or longer["root"]>room',"a1_frames.py",()),
("a3a-pair keeps 64","compiler/m2/machine/a1_bundle.py",'["profile"] in E3_PROFILES else DEPTH','["profile"] in ("a3b-pair","a4-pair") else DEPTH',"a1_frames.py",()),
("the printer leaves the outermost frame out","compiler/m2/runtime/a1_records.c","    for (;;frame=frame->inner) {\n","    if (frame!=f) frame=frame->inner;\n    for (;;frame=frame->inner) {\n","a1_deep.py",("--starts",))]
def fault(j):
    k,(what,f,a,b,t,more),back=j; r=tree(f"f{k}{len(back)}",*back); s=(r/f).read_text(); assert s.count(a)==1,what; (r/f).write_text(s.replace(a,b)); c=test(r,t,f"w{k}{len(back)}",*more); return f"{'without' if back else 'with   '} 6-tests | {what} | {t} exit {c[0]} {c[1]}"
def seven(t): r=tree("seven-"+t,((),"7-one-thousand.patch")); return f"with 7-one-thousand | {t} exit {test(r,t,'ws-'+t)}"
jobs=[(fault,(k,f,b)) for k,f in enumerate(FAULTS) for b in ((),((("-R",),"6-tests.patch"),))]+[(seven,"a1_frames.py"),(seven,"a1_deep.py")]
# only the a1_deep/a1_frames part of 6-tests is taken back; stream_compare isn't in it
with ThreadPoolExecutor(3) as ex:
    for x in ex.map(lambda j:j[0](j[1]),jobs): print(x,flush=True)
