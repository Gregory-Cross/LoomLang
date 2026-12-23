"""faults.py TREE WORK [N/OF]: twelve faults over the five steps, each alone in a copy of the tree, each against one test that stays in the repository.
A fault counts as noticed only if the same test passes on the tree without it (first run). LOOM: BUILD = build.py of the evaluator's session, BOTH = on_linux.py's folder."""
import json,os,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
T,W=Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(); W.mkdir()
M="compiler/m2/"; D=M+"development/"; RT=M+"runtime/"; ML="reference/ocaml/src/program.ml"
linux=lambda t,*a:lambda r,w:[sys.executable,"-B",os.environ["BOTH"]+"/on_linux.py",f"{r}/{D}{t}",f"{w}/out",*a]
plain=lambda f,*a:lambda r,w:[sys.executable,"-B",f"{r}/{f}",*a]
def evaluator(r,w): return ["bash","-c",f"{sys.executable} -B {os.environ['BUILD']} {r} {w}/ev >/dev/null && {sys.executable} -B {r}/{M}editions/E4/tests/run.py --set large --jobs 1 --show 1 --cmd '{w}/ev/evaluator {{key}} {{observer}} program-stdin {{bytes}}'"]
def quick(r,w): return [sys.executable,"-B",f"{r}/reference/ocaml/linux-quickstart.py",f"{w}/q","build"]
F=[("1 evaluator","the last pass of a division leaves out the top digit of the remainder",ML,"Option.iter (fun bits -> if place < Array.length bits then bits.(place) <- bit) remainder","Option.iter (fun bits -> if place+1 < Array.length bits then bits.(place) <- bit) remainder","E4/tests/run.py",evaluator),
("1 evaluator","and, or, xor cost one step more",ML,"ignore widest; r + 1","ignore widest; r + 2","E4/tests/run.py",evaluator),
("1 evaluator","program.ml changes and its pin doesn't",ML,"buffer has b+1 places and","buffer has b+1 place  and","linux-quickstart.py build",quick),
("2 compiler","a report always says edition 3",M+"machine/calls.py","str(len(grounds)), a2_subject.edition_name(profile)[1:], *columns","str(len(grounds)), \"3\", *columns","a4_ends.py",linux("a4_ends.py")),
("2 compiler","a sum meets the account without a message",RT+"a1_runtime.c","{ A4_NOTE(r,e->i,A4_LIMIT_ACCOUNT); return fail(r,\"account capacity\"); }\n    e->deficit.w=a1_short(r->o->work,r->spent.w+e->q.w);","return fail(r,\"account capacity\");\n    e->deficit.w=a1_short(r->o->work,r->spent.w+e->q.w);","a4_ends.py",linux("a4_ends.py")),
("2 compiler","a right shift by one digit less counts as a far one",RT+"a4_event.h","op==A4_SHR && y->width>bits(x->width)","op==A4_SHR && y->width>=bits(x->width)","a4_compared.py",linux("a4_compared.py","--starts")),
("3 tests","the list calls a run that met a limit a match",D+"a4_set.json",'"far-shl-1-65b-64.5-1":','"far-shl-1-65b":',"a4_set.py --only far-shl-1",linux("a4_set.py","--only","far-shl-1-65b")),
("4 gate","a program that only reports is let through",M+"integration/p2_gate.py",'ONLY_MATCH = ("a4-pair",)',"ONLY_MATCH = ()","p2_e4_test.py",plain(M+"integration/p2_e4_test.py")),
("4 gate","the comparer doesn't look at the slots of a division's pair",D+"stream_compare.py",'if len(one["slots"]) != 2 or (one["slots"] != new[:2] if parts else any(slot in new for slot in one["slots"])):','if len(one["slots"]) != 2:',"stream_compare_test.py",plain(D+"stream_compare_test.py")),
("5 depth","a form that waits is shown with the innermost child, not its own",RT+"a1_records.c","p=nodes+q->parent; child=q; }\n            if (!p) break;","p=nodes+q->parent; child=at; }\n            if (!p) break;","a1_deep.py --starts",linux("a1_deep.py","--starts")),
("5 depth","the computed limit is one call too many",M+"machine/a1_bundle.py","return max(depth,DEPTH)","return max(depth+1,DEPTH)","a1_frames.py",linux("a1_frames.py")),
("5 depth","the comparer keeps 64 whatever the image's limit is",D+"stream_compare.py",'DEPTH = static["source_set"]["stack"]["D"]','DEPTH = 64',"stream_compare_test.py",plain(D+"stream_compare_test.py"))]
def run(tree,cmd,w):
    w.mkdir(parents=True); env=dict(os.environ,LOOM_TREE=str(tree),LOOM_WORK=str(w),TMPDIR=str(w))
    p=subprocess.run(cmd(tree,w),env=env,capture_output=True,text=True,cwd=w); said=[x for x in (p.stdout+"\n"+p.stderr).splitlines() if x.strip()]
    pick=[x for x in said if x.startswith(("AssertionError","different"))]; return p.returncode,(pick or said or [""])[-1][:230]
sound={}
def whole(k):
    t,cmd=k; return t,run(T,cmd,W/("sound-"+t.split("/")[-1].replace(" ","_")))
def one(j):
    i,(step,what,f,a,b,test,cmd)=j; w=W/str(i); r=w/"tree"; w.mkdir(); shutil.copytree(T,r,ignore=shutil.ignore_patterns(".git","playground","docs"))
    t=(r/f).read_bytes().decode(); assert t.count(a)==1,(what,t.count(a)); (r/f).write_bytes(t.replace(a,b).encode())
    got=run(r,cmd,w/"run"); shutil.rmtree(r); return step,what,f,test,got
for j in F:
    if (T/j[2]).read_bytes().decode().count(j[3])!=1: sys.exit("not once: "+j[1])
tests={j[5]:j[6] for j in F}
with ThreadPoolExecutor(4) as ex:
    for t,g in ex.map(whole,tests.items()): sound[t]=g; print("without a fault:",t,"exit",g[0],flush=True)
    bad=0
    for step,what,f,test,(code,said) in ex.map(one,enumerate(F)):
        ok=code!=0 and sound[test][0]==0; bad+=not ok
        print(("NOTICED " if ok else "MISSED  ")+f"| {step} | {what} | {f} | {test} | exit {code}: {said}",flush=True)
print(len(F),"faults,",len(F)-bad,"noticed"); sys.exit(bool(bad))
