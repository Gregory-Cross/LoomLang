"""Faults planted in the staged text of an evaluator: does limits.py (and the test of dot/0560, and a4_limit.py) see each?
python3 -B plants.py EDITION BUILD LIMITS.py DOT-RUN.py|- A4_LIMIT.py|- WORK [first,last]
Only the three faults of the width are shown to a4_limit.py, which meets no other limit."""
import concurrent.futures as cf, os, shutil, subprocess, sys
from pathlib import Path
A=lambda *x:x
STEP="                if !steps > walk_bound then begin"
OWN=[
 A("a build limit reads one byte more","driver","if (((size) > (input_bound))) then","if size > input_bound + 1 then"),
 A("input limit only for `ordinary`","driver","if (((size) > (input_bound))) then",'if size > input_bound && Sys.argv.(2) = "ordinary" then'),
 A("too long an input is cut, not named","driver","if (((size) < (0))) then","let size = min size input_bound in if size < 0 then"),
 A("an empty array isn't counted","json_in","    | '[' ->\n      open_container path depth;","    | '[' ->\n      if !pos + 1 < n && text.[!pos + 1] = ']' then incr pos else open_container path depth;"),
 A("an object isn't counted","json_in","    | '{' ->\n      open_container path depth;","    | '{' ->\n      incr pos;"),
 A("input and literals each have a limit","program","      let walk reserved root start =\n","      let walk reserved root start =\n        if not reserved then steps := 0;\n"),
 A("reserved values go on with the count","program","      steps := 0;\n      List.iter (fun r -> walk true","      List.iter (fun r -> walk true"),
 A("one reserved fault more","program","if !reserved_total > walk_bound then","if !reserved_total > walk_bound + 1 then"),
 A("no limit on faults, older route","program","if (((next) > (walk_bound))) then","if false then"),
 A("one entry more, older route","program","(_loom_ord4_116447_0) > (_loom_ord4_116447_1)) then","_loom_ord4_116447_0 > _loom_ord4_116447_1 + 1) then"),
 A("the limit names another number","program",'the walk of the admitted roots reached its bound of %d entries" walk_bound in','the walk of the admitted roots reached its bound of %d entries" (walk_bound + 1) in'),
 A("no limit on places","program","Hashtbl.length checked >= walk_bound","false"),
 A("no limit on contexts","program","(_loom_ord4_143290_0) > (_loom_ord4_143290_1)) then","_loom_ord4_143290_0 > max_int) then"),
 A("one event more","program","if (((count) > (event_bound))) then","if count > event_bound + 1 then"),
 A("CAPPED told as undecided","program",'"status", str "CAPPED"]','"status", str "conditional answer undecided"]'),
 A("no limit on visits of an admission","admission","    incr visits;\n",""),
 A("an admission one level less","admission","let depth = List.length path in","let depth = List.length path + 1 in"),
]
WIDE=[
 A("width limit told as a refusal","driver","failed_exit 4","failed_exit 2"),
 A("the width named is one less","program","site visit (Nat.to_decimal n) digits_bound);","site visit (Nat.to_decimal (Nat.sub_trunc n Nat.one)) digits_bound);"),
 A("the limit of E4 holds for E3 too","program","if e4 s.profile then Bits.grown ~site ~visit construction else Bits.small construction in","Bits.grown ~site ~visit construction in"),
]
MODULES="nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
def plant(path,old,new):
    t=path.read_text(encoding="utf-8")
    if old not in t and new in t:return
    assert t.count(old)==1,(old,t.count(old));path.write_text(t.replace(old,new),encoding="utf-8")
def cc(folder,*a):subprocess.run(["ocamlopt","-w","-a",*a],cwd=folder,check=True,capture_output=True)
def one(k):
    what,module,old,new=ALL[k];w=work/str(k);w.mkdir();b=w/"build";b.mkdir()
    for f in build.iterdir():
        if f.suffix in(".ml",".mli",".cmi",".cmx",".o"):shutil.copy2(f,b)
    try:
        plant(b/(module+".ml"),old,new)
        for m in MODULES[MODULES.index(module):]:cc(b,"-open","Compat","-c",m+".ml")
        cc(b,"-o","evaluator","compat.cmx",*(m+".cmx" for m in MODULES))
    except (AssertionError,subprocess.CalledProcessError) as e:return what,"NOT PLANTED "+str(getattr(e,"stderr",e))[:200]
    out=[]
    def verdict(p):
        lines=(p.stdout+p.stderr).decode(errors="replace").splitlines();bad=[l for l in lines if l.startswith("FAILED ") or "Error" in l or '"failed"' in l]
        return ("seen: " if p.returncode else "NOT SEEN: ")+(bad[0][:150] if bad and p.returncode else "")
    out.append("new "+verdict(subprocess.run([sys.executable,"-I","-B",limits,str(b),str(w/"copy")],capture_output=True)))
    if dot!="-":
        d=w/"bin";d.mkdir();real=shutil.which("ocamlc");s=d/"ocamlc"
        s.write_text("#!%s\nimport sys,os;sys.path.insert(0,%r);sys.dont_write_bytecode=True\nimport plants;from pathlib import Path\nif sys.argv[-1]==%r:plants.plant(Path(sys.argv[-1]),%r,%r)\nos.execv(%r,[%r]+sys.argv[1:])\n"%(sys.executable,str(Path(__file__).parent),module+".ml",old,new,real,real));s.chmod(0o755)
        out.append("dot "+verdict(subprocess.run([sys.executable,"-B",dot,"E"+ed],capture_output=True,env=dict(os.environ,PATH=str(d)+":"+os.environ["PATH"]))))
    if a4!="-" and k>=len(OWN):out.append("a4 "+verdict(subprocess.run([sys.executable,"-B",a4,str(b),str(w/"a4")],capture_output=True)))
    return (what,*out)
if __name__=="__main__":
    ed,build,limits,dot,a4,work=sys.argv[1:7];part=slice(*map(int,sys.argv[7].split(","))) if len(sys.argv)>7 else slice(None);build,limits,work=Path(build).resolve(),str(Path(limits).resolve()),Path(work).resolve();work.mkdir()
    dot,a4=(x if x=="-" else str(Path(x).resolve()) for x in(dot,a4));ALL=OWN+(WIDE if ed=="4" else [])
    with cf.ThreadPoolExecutor(2) as p:
        for r in p.map(one,range(len(ALL))[part]):print(" | ".join(r),flush=True)
