"""faults.py SCRATCH [NUMBER...] : my faults in lines that differ between the forerunner and the final series, each with the kept tests that INSTALL runs for that file."""
import sys,os,shutil,subprocess,pathlib,time
from concurrent.futures import ThreadPoolExecutor
S=sys.argv[1]; T=S+"/mend"; m="compiler/m2/"; d=m+"development/"; i=m+"integration/"
BO=d+"broken_off_test.py"; SC=d+"stream_compare_test.py"; RT=m+"editions/E4/tests/run_test.py"; FR="L:"+d+"a1_frames.py"; WR=d+"writer_refusal.py"; TW=d+"a4_texts.py --writer"
L=lambda n,*a:"L:"+d+n+".py"+" ".join(("",)+a)
F=[
 ("the comparers do not know `document:`",m+"a1_compare.py","(?:refused|program|document|reader)","(?:refused|program|reader)",[BO,SC]),
 ("the comparers do not know `reader:`",m+"a1_compare.py","(?:refused|program|document|reader)","(?:refused|program|document)",[BO,SC]),
 ("the comparers take capital letters",m+"a1_compare.py",'rb"(?m)^(?:refused','rb"(?mi)^(?:refused',[BO,SC]),
 ("the runner takes blanks before the colon",m+"editions/E4/tests/run.py","document|reader):","document|reader) *:",[RT]),
 ("words beside a right record count as incomplete at any exit",m+"a1_compare.py","k is None and code==0 and out==reference","k is None and out==reference",[BO,SC]),
 ("an own stop names the last debit in place of the selected one",m+"a1_compare.py",'said.update(available=item["settled"],selected_debit=item["event_debit"])','said.update(available=item["settled"],selected_debit=item["latest_debit"])',[BO,SC]),
 ("the selected event is taken at any visit",d+"stream_compare.py",'[item[k] for k in ("definition", "occurrence", "visit")] == self.selection','[item[k] for k in ("definition", "occurrence")] == self.selection[:2]',[BO,SC]),
 ("a no of a1_bind goes on",m+"machine/check_image.py",'{"a1_close", "a1_select", "a1_match"} |','{"a1_close", "a1_select", "a1_match", "a1_bind"} |',[FR]),
 ("a no of a1_open goes on",m+"machine/check_image.py",'{"a1_close", "a1_select", "a1_match"} |','{"a1_close", "a1_select", "a1_match", "a1_open"} |',[FR]),
 ("a no of a1_receive goes on",m+"machine/check_image.py",'{"a1_close", "a1_select", "a1_match"} |','{"a1_close", "a1_select", "a1_match", "a1_receive"} |',[FR]),
 ("declarations that differ are no fault of the start",m+"runtime/a1_runtime.c","!valid_schedule(im,o) || !same_declarations(im,o) || strcmp","!valid_schedule(im,o) || strcmp",[L("a4_set","--only","refuses"),L("a4_ends")]),
 ("an unread offer says nothing of a refusal",m+"integration/child.c",'if (!w.resource_error) fprintf(stderr, "refused','if (0) fprintf(stderr, "refused',[L("a4_set","--only","refuses"),L("a4_ends")]),
 ("a rule may lack its body for the writer",m+"machine/a2_subject.py",'set(rule) == {"patterns", "body"}','"patterns" in rule',[WR,TW]),
 ("the writer says nothing of bytes that are no text",m+"machine/a1_emit.py",'raise ValueError("no UTF-8 at byte "+str(error.start)) from None','raise',[WR,TW]),
]
def one(k):
    what,f,a,b,tests=F[k]; C=f"{S}/plm/{k}"; shutil.rmtree(C,ignore_errors=True); os.makedirs(C); t0=time.time()
    subprocess.run(f"cd {T} && tar c compiler reference/ocaml | tar x -C {C}",shell=True,check=True)
    p=pathlib.Path(C,f); t=p.read_bytes().decode(); assert t.count(a)==1,(what,t.count(a)); p.write_bytes(t.replace(a,b).encode()); seen=[]
    if "/editions/E4/tests/" in f:
        import hashlib; s=pathlib.Path(C,m+"editions/E4/tests/SHA256SUMS"); x=s.read_text(); o=hashlib.sha256(t.encode()).hexdigest(); s.write_bytes(x.replace(o,hashlib.sha256(p.read_bytes()).hexdigest()).encode())
    for q in tests:
        env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",LOOM_TREE=C,LOOM_EVALUATOR=S+"/ev-fin/evaluator",LOOM_WORK=C+"/w"); os.makedirs(C+"/w",exist_ok=True)
        if q.startswith("L:"):
            n,*r=q[2:].split(); c=["python3","-B",S+"/me/linux/on_linux2.py",f"{C}/{n}",f"{C}/out-{len(seen)}",*r]
        else: c=["python3","-B",*q.split()]
        r=subprocess.run(c,cwd=C,env=env,capture_output=True,text=True); seen.append((q.split("/")[-1],r.returncode,(r.stdout+r.stderr).strip().split("\n")[-1][-160:]))
    shutil.rmtree(C); return k,what,seen,round(time.time()-t0)
ks=[int(x) for x in sys.argv[2:]] or range(len(F))
with ThreadPoolExecutor(3) as ex:
    for k,w,s,t in ex.map(one,ks): print(k+1,"SEEN    " if any(x[1] for x in s) else "NOT SEEN",w,f"{t}s",*("\n      %s exit %s %s"%x for x in s),flush=True)
