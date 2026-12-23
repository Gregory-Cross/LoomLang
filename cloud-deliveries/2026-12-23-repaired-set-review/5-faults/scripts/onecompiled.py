"""onecompiled.py TREE FILE...: the answers of compiled programs of TREE under both observers, compared with the decided evaluator."""
import sys,tempfile,json,subprocess
sys.path.insert(0,'E3/tests')
import run as R
tree=sys.argv[1]; REF='../ref-decided-src/ref'
with tempfile.TemporaryDirectory() as t:
    C=R.Compiled(tree,t)
    for f in sys.argv[2:]:
        raw=open(f,'rb').read()[:-1]; d=json.loads(raw); a=C.answers(d["start"],raw)
        for o in R.OBSERVERS:
            p=subprocess.run([REF,d["batch"]+"/"+d["start"],o,"program-stdin",str(len(raw))],input=raw,capture_output=True)
            x=a if a=="rules" else (a[1] if isinstance(a,tuple) else a)[o]
            same= x!="rules" and x[0]==p.returncode and x[1]==p.stdout
            print(f.split('/')[-1],o,"agrees" if same else "DIFFERS",("" if x=="rules" else (x[0],x[2][:160])) if not same else "")
