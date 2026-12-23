# every run of the 13 suites, and the shelf, as record files: capt.py CLONE EVALUATOR OUTDIR
import pathlib,runpy,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
clone,ev,out=map(pathlib.Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True);sys.dont_write_bytecode=True;sys.set_int_max_str_digits(0)
r=runpy.run_path(str(clone/'reference/ocaml/run.py'));jobs=[]
for s,(gen,_) in r['SUITES'].items():
    for i,(n,os_,*a) in enumerate(gen({})):
        for o in os_:jobs.append((s,i,n,o,a))
def go(j):
    s,i,n,o,a=j;data=None
    if a[0]=='program' and len(a[1])>=120000:data=bytes.fromhex(a[1]);a=['program-stdin',str(len(data))]
    b=subprocess.run([str(ev),n,o,*a],input=data,capture_output=True).stdout
    if b:(out/f'{s}-{i}-{o}.jsonl').write_bytes(b)
    return bool(b)
with ThreadPoolExecutor(2) as x:print(sum(x.map(go,jobs)),'of',len(jobs))
