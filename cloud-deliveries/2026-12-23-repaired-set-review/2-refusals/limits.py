"""Two evaluators with a changed bound, on the whole set. Usage: python3 -I limits.py BASE SETDIR WORK"""
import sys,os,subprocess,shutil
B,T,W=sys.argv[1:]
FILES="admission.mli nat.mli program.mli resolved_graph.mli json.mli core.mli arithmetic.mli resolved_graph.ml nat.ml json.ml core.ml arithmetic.ml probe_switch.ml json_in.mli json_in.ml admission.ml program.ml driver.ml".split()
V={'unchanged':[],
'reserved labels without a bound':[('if !steps > walk_bound then begin','if !steps > walk_bound && not reserved then begin',1)],
'every walk bound 120,000 instead of 100,000, words unchanged':[('let walk_bound = 100_000','let walk_bound = 120_000',1),('of %d entries" walk_bound','of %d entries" 100_000',3)],
'every walk bound 99,999 instead of 100,000, words unchanged':[('let walk_bound = 100_000','let walk_bound = 99_999',1),('of %d entries" walk_bound','of %d entries" 100_000',3)]}
for n,ed in V.items():
    d=W+'/v'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    for f in FILES+['compat.ml']: shutil.copy(B+'/'+f,d)
    s=open(d+'/program.ml').read()
    for o,w,c in ed: assert s.count(o)==c,(n,s.count(o)); s=s.replace(o,w)
    open(d+'/program.ml','w').write(s)
    subprocess.run(['ocamlopt','-w','-a','-c','compat.ml'],cwd=d,check=True); subprocess.run(['ocamlopt','-w','-a','-open','Compat','-o','ref','compat.cmx']+FILES,cwd=d,check=True)
    p=subprocess.run([sys.executable,'-B',T+'/run.py','evaluator',d+'/ref','-','decided'],capture_output=True,text=True)
    print(n,'| exit',p.returncode,'|',[l for l in p.stdout.splitlines() if 'documents in the set' in l],[l for l in p.stdout.splitlines() if l.startswith('FAILED ')])
