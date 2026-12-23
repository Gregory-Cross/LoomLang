"""suites.py REPO EXECUTABLE regular|probe : the 13 suites of reference/ocaml/run.py against the digests bound there, as run.py judges them:
the five bound refusals (exit 2, exact message, no record) count as right and their message is no diagnostic."""
import hashlib,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
repo,exe,prof=sys.argv[1],os.path.abspath(sys.argv[2]),sys.argv[3]; sys.dont_write_bytecode=True; sys.path.insert(0,repo+'/reference/ocaml'); import run
def one(a):
    p=subprocess.run(a[1],stdin=subprocess.DEVNULL,capture_output=True,timeout=60); return a[0],p.returncode,p.stdout,p.stderr
bad=total=0
with ThreadPoolExecutor(4) as pool:
    for name,(starts,count) in run.SUITES.items():
        plan=[(key,[exe,key,ob,*rest]) for key,allowed,*rest in starts({}) for ob in allowed]
        out,err=b'',b''; wrong=[]; refused=0
        for key,code,a,b in pool.map(one,plan):
            r=run.REFUSALS.get(key)
            if r is not None:
                *before,last=b.splitlines(keepends=True) or [b'']
                if code==2 and not a and last.rstrip(b'\r\n')==r: refused+=1; b=b''.join(before)
                else: wrong.append(key)
            elif code: wrong.append(key)
            out+=a; err+=b
        h=lambda x:(len(x),hashlib.sha256(x).hexdigest())
        rec=h(out)==run.REFERENCE_RECORDS[name][None]; want=(run.PROGRAM_DIAGNOSTICS.get(name) or run.REFERENCE_DIAGNOSTICS['probe'][None]) if prof=='probe' else (0,hashlib.sha256(b'').hexdigest())
        ok=rec and h(err)==want and not wrong and len(plan)==count; bad+=not ok; total+=len(plan)
        print('%-11s %4d runs %8d bytes  records %s  diagnostics %s  bound refusals %d %s'%(name,len(plan),len(out),'EQUAL' if rec else 'DIFFER','EQUAL' if h(err)==want else 'DIFFER',refused,wrong or ''))
print(prof,'runs',total,'suites that differ',bad); sys.exit(bool(bad))
