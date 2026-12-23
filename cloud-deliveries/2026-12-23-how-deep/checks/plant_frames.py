import os,shutil,subprocess,sys,json
from pathlib import Path
W=Path(os.environ["W"])
P=[(None,None,None),
("a1_bundle.py","-STACK_MARGIN-PROBE_BOUNDARY","-STACK_MARGIN"),
("a1_bundle.py",'longer["root"]>room','longer["root"]>=room'),
("a1_bundle.py","return max(depth,DEPTH)","return depth"),
("a1_bundle.py","return max(depth,DEPTH)","return max(depth+1,DEPTH)"),
("a1_bundle.py",'in E3_PROFILES else DEPTH','!="" else DEPTH'),
("a1_bundle.py","keep,depth)\n    bound","keep)\n    bound"),
("a1_bundle.py","stack_walk(frames,called,depth)\n    meta","stack_walk(frames,called)\n    meta"),
("calls.py","chain = longest(weights, edges, depth)","chain = longest(weights, edges)"),
("check_image.py",', manifest["stack"]["D"])',")"),
]
def one(k):
    f,o,n=P[k]; t=W/("pf%d"%k); shutil.rmtree(t,ignore_errors=True); shutil.copytree(W/"t3/compiler",t/"compiler"); 
    if f:
        p=t/"compiler/m2/machine"/f; s=p.read_text(); assert s.count(o)==1,(o,s.count(o)); p.write_text(s.replace(o,n))
    e=dict(os.environ,LOOM_TREE=str(t),LOOM_WORK=str(t/"w")); (t/"w").mkdir()
    r=subprocess.run([sys.executable,"-B",os.environ["LOOM_RUNNER"]+"/on_linux.py",str(t/"compiler/m2/development/a1_frames.py"),str(t/"o")],env=e,capture_output=True,text=True,timeout=90)
    try: d=json.loads(r.stdout)["failed"]
    except Exception: d=[r.stderr[-200:]]
    shutil.rmtree(t); return "%s -> exit %d, %d failed: %s"%((f,o[:40],n[:40]) if f else "as it is",r.returncode,len(d),d[:3])
from concurrent.futures import ThreadPoolExecutor
for x in ThreadPoolExecutor(3).map(one,range(len(P))): print(x,flush=True)
