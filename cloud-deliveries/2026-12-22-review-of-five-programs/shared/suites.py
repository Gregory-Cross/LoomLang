import sys,hashlib,subprocess
sys.path.insert(0,"/home/user/LoomLang/reference/ocaml"); import run
from concurrent.futures import ThreadPoolExecutor
def one(a): 
    r=subprocess.run([sys.argv[1]+"/ref",*a],capture_output=True); assert r.returncode==0,r.stderr[:300]; return r.stdout
with ThreadPoolExecutor(4) as ex:
  for s in ["a3b","b3","b4","b6","b8","b14"]:
    A=[(k,o,*rest) for k,obs,*rest in run.program_arguments(s+"-program-starts.json")({}) for o in obs]
    b=b"".join(ex.map(one,A)); g=(len(b),hashlib.sha256(b).hexdigest())
    print(s,len(A),*g,"EQUALS bound capture" if g==tuple(run.REFERENCE_RECORDS[s][None]) else "DIFFERS",flush=True)
