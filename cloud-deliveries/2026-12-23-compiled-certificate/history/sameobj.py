"""sameobj.py COPY OLD.json BASE.json N : does gcc make the same object of the old text and the base's, in the runtime of COPY? (S)"""
import sys,os,json,subprocess,tempfile,pathlib,collections
sys.dont_write_bytecode=True
copy,old,base,n=sys.argv[1:5];rt=copy+"/compiler/m2/runtime"
A,B=(json.load(open(f)) for f in(old,base));c=collections.Counter()
step=max(1,len(A)//int(n))
with tempfile.TemporaryDirectory(dir=os.environ["S"]+"/hist") as t:
    for a,b in list(zip(A,B))[::step][:int(n)]:
        o=[]
        for x in(a,b):
            p=pathlib.Path(t,"program.c")
            p.write_text("#define LOOM_A1 1\n#define A1_DEVELOPMENT 0\n#define LOOM_A2 1\n#define LOOM_A3 1\n#define A1_FILL 0\n#define A1_DEPTH 64\n"+x["production"])
            q=subprocess.run(["gcc","-std=c11","-O1","-Wall","-Wextra","-I",rt,"-I",os.environ["S"]+"/rig/shim","-c",p,"-o",t+"/o"],capture_output=True,text=True)
            if q.returncode:c["C error: "+q.stderr[:200]]+=1;o.append(None);continue
            if "missing-field-init" in q.stderr:c["warned: missing initializer"]+=1
            elif q.stderr:c["warned: "+q.stderr[:150]]+=1
            o.append(pathlib.Path(t,"o").read_bytes())
        c["same object" if o[0] and o[0]==o[1] else "other object"]+=1
print(old.split("/")[-1],dict(c))
