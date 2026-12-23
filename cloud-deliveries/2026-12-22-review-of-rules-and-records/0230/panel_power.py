"""Does the author's census see the case that matters? Three faults in the plan side (model_machine.py), each only at a jump into a definition by rules.
The author's whole panel (compare.py, supplement.py) runs in fresh copies. A panel that finishes has not seen the fault. usage: panel_power.py DOT_0230_DIR WORKDIR"""
import pathlib, shutil, subprocess, sys
src, work = map(pathlib.Path, sys.argv[1:3])
JUMP = "        current=transfer(site,a,target,values,replacing,visit)\n"
HEADS = "        for idx,(head,body) in enumerate(heads):\n"
FAIL = 'terminal=("failure",f,locus,callvisit,vals,()); raise Halt'
FAULTS = {
 "none": [],
 "matcher tries only the last head after a jump": [(HEADS, "        for idx,(head,body) in list(enumerate(heads))[(len(heads)-1 if jumped_now[0] else 0):]:\n")],
 "failure after a jump names the first vector": [(FAIL, 'terminal=("failure",f,locus,callvisit,first.get(f,vals) if jumped_now[0] else vals,()); raise Halt')],
 "failure after a jump names the first call": [(FAIL, 'terminal=("failure",f,*(entered.get(f,(locus,callvisit)) if jumped_now[0] else (locus,callvisit)),vals,()); raise Halt')],
 "control: a failure at any call names no argument": [(FAIL, 'terminal=("failure",f,locus,callvisit,(),()); raise Halt')]}
for n, (name, edits) in enumerate(FAULTS.items()):
    d = work / ("power%d" % n); shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    for f in ("panel.py", "compare.py", "supplement.py", "model_recursive.py", "model_machine.py"): shutil.copy(src / f, d / f)
    text = (d / "model_machine.py").read_text()
    for old, new in edits: assert text.count(old) == 1, old; text = text.replace(old, new)
    old = "        nonlocal activated\n"; assert text.count(old) == 1 and text.count(JUMP) == 1
    text = text.replace(old, old + "        jumped_now[0]=tail\n        if not tail: first[target]=vs; entered[target]=(site,cv)\n").replace("    class Halt(Exception): pass\n", "    class Halt(Exception): pass\n    jumped_now=[False]; first={}; entered={}\n")
    (d / "model_machine.py").write_text(text)
    out = []
    for script in ("compare.py", "supplement.py"):
        r = subprocess.run([sys.executable, "-B", script], cwd=d, capture_output=True, text=True); out.append("finished, sees nothing" if not r.returncode else "stops: " + r.stderr.strip().splitlines()[-1][:80])
    # The same fault against the smallest start that has the case: countdown by rules, two layers, base head missing.
    probe = """
from panel import *
from model_recursive import run as a
from model_machine import run as b
two=tag("a",1,tag("a",1,tag("a",0,5)))
down={"root":(("e",),F("f",R("e")),()),"f":(("q",),None,(((pat(("a",1),var="x"),),F("f",R("x"))),((pat(("a",0)),),L(7))))}
print("sees" if a(annotate(down),two,(99,9),("root.entry",1))!=b(annotate(down),two,(99,9),("root.entry",1)) else "same")"""
    r = subprocess.run([sys.executable, "-B", "-c", probe], cwd=d, capture_output=True, text=True); print("%-50s compare.py %s | supplement.py %s | countdown by rules: %s" % (name, *out, r.stdout.strip() or r.stderr[-200:]), flush=True)
