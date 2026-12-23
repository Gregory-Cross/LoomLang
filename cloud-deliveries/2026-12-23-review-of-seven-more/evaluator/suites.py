# Runs every suite of reference/ocaml/run.py on a Linux build and compares with its pinned digests.
# usage: python3 -B suites.py REPOSITORY EVALUATOR
import sys,subprocess,hashlib
sys.dont_write_bytecode=True; sys.path.insert(0,sys.argv[1]+'/reference/ocaml'); import run
bad=0
for s,(g,cnt) in run.SUITES.items():
    h=hashlib.sha256(); n=b=0
    for key,obs,sel,*a in g({}):
        for o in obs:
            d=subprocess.run([sys.argv[2],key,o,sel,*a],capture_output=True).stdout; h.update(d); n+=1; b+=len(d)
    ok=(b,h.hexdigest())==run.REFERENCE_RECORDS[s][None] and n==cnt; bad+=not ok
    print(s,n,b,h.hexdigest(),'SAME' if ok else 'DIFFERENT')
sys.exit(bad)
