"""twenty_faults.py TREE EVALUATOR_BUILD WORK PART OF : one fault at a time in a copy of the tree; which kept tests notice it? Each test has passed on the tree as it is.
A fault of the evaluator is put into its staged source and linked again, since the build refuses other sources by their digest (that refusal isn't counted here)."""
import shutil,subprocess,sys,os
from pathlib import Path
T,EV,W=map(Path,sys.argv[1:4]); part,of=int(sys.argv[4]),int(sys.argv[5]); HERE=Path(__file__).resolve().parent
N="compiler/m2/"; D=N+"development/"; I=N+"integration/"; R=N+"runtime/"; ML="reference/ocaml/src/program.ml"
py=lambda *a:[sys.executable,"-B",*a]
SETRUN=("set","ml"); L=lambda t:("linux:"+t,"c")
C=[L("a4_compared"),L("a4_ends"),L("a4_set")]
F=[
(1,"evaluator: two sweeps a round are paid, not three",ML,"(Nat.add (scale 3 span) Nat.one)","(Nat.add (scale 2 span) Nat.one)",["set"]),
(2,"evaluator: xor of equal widths may keep the width",ML,"interval Nat.one (n (max 1 (a - 1)))","interval Nat.one (n (max 1 a))",["set"]),
(3,"evaluator: a certified end that is just covered",ML,"(two_to power) plus) minus > 0","(two_to power) plus) minus >= 0",["set"]),
(4,"evaluator: the limit on the width is one lower",ML,"(Nat.of_int digits_bound) <= 0","(Nat.of_int digits_bound) < 0",["set","a4_limit"]),
(5,"image: a shift is certified one later",R+"a4_nat.c","b>=2 && b-2>=grant","b>=2 && b-2>grant",C),
(6,"image: least width of `and`",R+"a4_nat.c","lo=a==b ? a : 1; hi=least;","lo=a==b ? a : 2; hi=least;",C),
(7,"image: a shift is far one digit early",R+"a4_nat.c","bool gone=b>width(a);","bool gone=b>=width(a);",C),
(8,"image: quotient and remainder exchange their names",R+"a4_event.h","n->id=(name){NULL,r->formed+1+j};","n->id=(name){NULL,r->formed+2-j};",C),
(9,"image: every program makes a standing zero",R+"a1_runtime.c","    if (!divides) return true;\n","",C),
(10,"image: the length of a line is not looked at",R+"a4_event.h","if (!a4_printable(width))","if (false && !a4_printable(width))",C),
(11,"compiler: the depth is computed with twice the room",N+"machine/a1_bundle.py",'if longer==total or longer["root"]>room:','if longer==total or longer["root"]>2*room:',[L("a1_frames"),L("a1_deep")]),
(12,"check of the image: always 64 frames",N+"machine/check_image.py",'manifest["stack"]["D"]','64',[L("a1_frames"),L("a1_deep")]),
(13,"gate: xor is no operation of edition 4",I+"p2_resolve.py",'"and", "or", "xor")','"and", "or")',["p2"]),
(14,"gate: operands of shl aren't looked at",I+"p2_receive_e3.py",'"divmod", "shl", "shr"','"divmod", "shr"',["p2"]),
(15,"gate: a row that stands twice in its table",I+"p2_runs.py","if len(same) != 1 or","if len(same) < 1 or",["p2"]),
(16,"comparer: digits of a division against its price",D+"stream_compare.py",'sum(len(n["binary_digits"]) for n in made) != digits','sum(len(n["binary_digits"]) for n in made) < 0',["compare"]),
(17,"long rows: two purchases that differ",D+"long_rows.py","need(first == second,","need(True,",["compare"]),
(18,"runner: too slow counts as different",N+"editions/E4/tests/run.py",'if code is None: return "incomplete"','if code is None: return "different"',["runner"]),
(19,"page: the price of a product",N+"editions/E4/EDITION.md","2(ab+R)","2ab+R",["page"]),
(20,"comparer: no room for the buffer is an unknown word",N+"a1_compare.py",',b"division buffer")',')',[L("a4_ends"),"compare"]),
]
MODULES=[l for l in (T/ML).parent.glob("*.ml")]
def run(k,cmd,tree,env): return subprocess.run(cmd,cwd=tree,env=env,capture_output=True,timeout=300).returncode
for n,what,file,old,new,tests in F[part::of]:
    at=W/f"f{n}"; tree=at/"t"; at.mkdir(parents=True); shutil.copytree(T,tree,ignore=shutil.ignore_patterns(".git","contrib","lean","graphs","playground")); ev=EV
    p=tree/file; b=p.read_bytes(); assert b.count(old.encode())==1,(n,b.count(old.encode())); p.write_bytes(b.replace(old.encode(),new.encode()))
    if file==ML:
        ev=at/"ev"; shutil.copytree(EV,ev); q=ev/"program.ml"; b=q.read_bytes(); assert b.count(old.encode())==1; q.write_bytes(b.replace(old.encode(),new.encode()))
        order=["compat",*__import__("runpy").run_path(str(T/"reference/ocaml/run.py"))["MODULES"]]
        subprocess.run(["ocamlopt","-w","-a","-open","Compat","-c","program.ml"],cwd=ev,check=True); subprocess.run(["ocamlopt","-w","-a","-open","Compat","-c","driver.ml"],cwd=ev,check=True)
        subprocess.run(["ocamlopt","-w","-a","-o","evaluator",*[m+".cmx" for m in order]],cwd=ev,check=True)
    env=dict(os.environ,LOOM_TREE=str(tree),LOOM_EVALUATOR=str(EV/"evaluator"),LOOM_WORK=str(at/"cc"),PYTHONDONTWRITEBYTECODE="1"); (at/"cc").mkdir(); out=[]
    S4=str(tree/N/"editions/E4/tests/run.py")
    for t in tests:
        if isinstance(t,tuple): cmds=[(t[0][6:],py(str(HERE/"on_linux2.py"),str(tree/D/(t[0][6:]+".py")),str(at/t[0][6:])))]
        elif t=="set": cmds=[("set",py(S4,"--set","large","--cmd",f"{ev}/evaluator {{key}} {{observer}} program-stdin {{bytes}}"))]
        elif t=="a4_limit": cmds=[(t,py(str(tree/D/"a4_limit.py"),str(ev),str(at/"limit")))]
        elif t=="p2": cmds=[(x,py(str(tree/I/(x+"_test.py")))) for x in ("p2_e4","p2_gate","p2_receive_e3","p2_runs","p2_verify")]
        elif t=="compare": cmds=[(x,py(str(tree/D/(x+".py")))) for x in ("stream_compare_test","long_rows_test","broken_off_test")]
        elif t=="runner": cmds=[("run --check",py(S4,"--check")),("run_test",py(str(tree/N/"editions/E4/tests/run_test.py"))),("broken_off_test",py(str(tree/D/"broken_off_test.py")))]
        else: cmds=[("a4_descriptor",py(str(tree/D/"a4_descriptor.py"))),("choice_shapes",py(str(tree/D/"choice_shapes.py"))),("run --check",py(S4,"--check")),("plan_runs kept",py(str(tree/D/"plan_runs.py"),"kept"))]
        for name,c in cmds:
            if run(name,c,tree,env): out.append(name)
    print(n,what,"|","NOTICED by "+", ".join(out) if out else "UNSEEN","| asked:",", ".join(t[0][6:] if isinstance(t,tuple) else t for t in tests),flush=True); shutil.rmtree(at)
