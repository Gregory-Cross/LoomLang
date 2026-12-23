"""usage: eval_check.py LEAN OLEANS SCRATCHFILE. Lean's evaluation against defs.py's ordinary definitions."""
import sys,subprocess,itertools,os,ast
from collections import Counter
from defs import *
lean,ol,tmp=sys.argv[1:]
ps=[list(p) for n in range(7) for p in itertools.permutations(range(1,n+1))]
qs=[a for n in range(15) for a in partitions(n)]
open(tmp,"w").write("\n".join(["P "+" ".join(map(str,p)) for p in ps]+["W "+" ".join(map(str,a)) for a in qs]))
o=subprocess.run([lean,"--run","Eval.lean",tmp],env={"PATH":os.environ["PATH"],"LEAN_PATH":ol},capture_output=True,text=True).stdout.splitlines()
assert len(o)==len(ps)+len(qs),len(o)
c=Counter()
for p,l in zip(ps,o):
    t,r=l.split("] ");i,m=map(int,r.split());t=Counter(ast.literal_eval(t+"]"))
    c["definitions agree" if (t,i,m)==(o_type(p),o_inv(p),o_maj(p)) else "DIFFER"]+=1
    c["fault (maj one lower) seen"]+=m!=o_maj(p)-1 
for a,l in zip(qs,o[len(ps):]):
    w=ast.literal_eval(l); c["witness good and equal to defs.py" if good(w,a) and w==witness(a) else "WITNESS BAD"]+=1
    c["fault (key sign) seen"]+=w!=witness(a,True)
print(dict(c))
