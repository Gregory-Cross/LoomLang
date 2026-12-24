"""Package tests only; no official evaluator source or build change."""
import pathlib,difflib,sys
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery'
root='reference/ocaml/tools/limit-twin/'
def changed(name):
 s=(d/name).read_text()
 if name=='panel.py':
  s=s.replace('q=pathlib.Path(__file__).resolve().parents[1]','q=pathlib.Path(os.environ["LOOM_TWIN_WORK"])\nrepo=pathlib.Path(os.environ["LOOM_TWIN_TREE"])')
 elif name=='twin.py':
  s=s.replace('q=pathlib.Path(__file__).resolve().parents[1]','q=pathlib.Path(os.environ["LOOM_TWIN_WORK"])\nrepo=pathlib.Path(os.environ["LOOM_TWIN_TREE"])').replace("q/ed/'reference/ocaml","repo/'reference/ocaml")
 elif name in ['legacy.py','legacy2.py','legacy3.py']:
  s=s.replace("q/ed/'reference/ocaml","panel.repo/'reference/ocaml")
 return s
runner='''"""Run the small-limit tests against an isolated changed regular-source copy.
Usage: python -B run.py E3|E4 [--mutations]  (requires OCaml 4.14.1 or suitable newer)
Do not run this inside the official build. No source lock or official binary is altered.
"""
import os,pathlib,sys,tempfile,time,shutil,json,contextlib,resource
repo=pathlib.Path(__file__).resolve().parents[4]
ed=sys.argv[1].lower()
assert ed in ("e3","e4")
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
start=time.monotonic()
with tempfile.TemporaryDirectory(prefix="loom-limit-twin-") as t:
 os.environ.update(LOOM_TWIN_WORK=t,LOOM_TWIN_TREE=str(repo))
 import twin,panel,legacy,legacy3,mutations
 regular=twin.stage(ed);twin.build(regular)
 shutil.copy2(regular/"evaluator",panel.q/("official-"+ed))
 out=twin.make(ed);twin.build(out)
 cases=list(panel.full(ed))+list(legacy.cases(ed))+list(legacy3.cases(ed))
 # Only final route controls, not exploratory incorrect forecasts.
 cases=[x for x in cases if x[3] not in ("occurrence","legacy-forms","legacy-root")]
 for n,b,w,g in cases:
  z=panel.report(n,b,w,g,out/"evaluator",panel.q/("official-"+ed))
  if g=="B13-completion":
   e,payload,_,_=panel.capture(out/"evaluator",b)
   assert e==0 and (b'"CAPPED"' in payload)==n.endswith("-9"),z
  elif g=="reserved-ground":
   assert z["exit"]==2 and z["bytes"]==0
   assert ("reached its bound" in z["diagnostic"])==n.endswith("-25"),z
  else:
   assert z["exit"]==w,z
   if w==0:assert z["same_bytes"],z
   if g in ("digits","zero-share") and w==0:assert "result" in z.get("end",[]),z
   if g=="precedence" and w==0:
    stop="work" if n.endswith("-work-short") else "construction" if n.endswith("-construction-short") else "planned"
    assert z.get("stop")==stop,z
   if w==4:assert z["prefix_exact"] and "result at d.r, visit 1, has 9 binary digits" in z["diagnostic"],z
  print(json.dumps(z,separators=(",",":")))
 if "--mutations" in sys.argv:
  assert ed=="e4", "the thirteen plants are E4 tests"
  assert mutations.run(ed,0,len(mutations.faults))
print("TOTAL_SECONDS",time.monotonic()-start)
'''
# The E3 patch includes same test machinery but default run E3 excludes E4 digits.
files={n:changed(n) for n in ('twin.py','panel.py','legacy.py','legacy2.py','legacy3.py','mutations.py')}
files['run.py']=runner
for ed in ['e3','e4']:
 patch=''
 for name,s in files.items():
  path=root+name
  patch+='diff --git a/'+path+' b/'+path+'\nnew file mode 100644\n'+''.join(difflib.unified_diff([],s.splitlines(True),fromfile='/dev/null',tofile='b/'+path))
 (d/(ed.upper()+'-LIMIT-TWIN.patch')).write_text(patch)
