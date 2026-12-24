"""Build modules from nothing, one after another, one thread each. usage: build.py LEANTREE OBJ LEAN MODULE..."""
import sys,subprocess,os,time,re
from pathlib import Path
root=Path(sys.argv[1]).resolve();obj=Path(sys.argv[2]).resolve();lean=sys.argv[3]
roots=[root/x for x in("E3","E3-shelf","E4","E4-shelf","E4-network")];done=set();T=time.time();n=0;warn=0
obj.mkdir(parents=True,exist_ok=True)
env={**os.environ,"LEAN_PATH":str(obj),"LEAN_NUM_THREADS":"1"}
def visit(m):
    global n,warn
    if m in done:return
    done.add(m)
    hit=[(r,r/(m.replace('.','/')+'.lean')) for r in roots if (r/(m.replace('.','/')+'.lean')).is_file()]
    if not hit:
        assert m.split('.')[0] in('Init','Lean','Std'),m;return
    assert len(hit)==1,hit
    r,f=hit[0]
    for l in f.read_text().splitlines():
        if l.startswith('import '):
            for d in l.split()[1:]:
                if d not in('public','meta','all'):visit(d)
    o=obj/(m.replace('.','/')+'.olean');o.parent.mkdir(parents=True,exist_ok=True)
    if o.exists():return
    t=time.time();p=subprocess.run([lean,'-j1','-s65536','--root='+str(r),str(f),'-o',str(o)],cwd=root/"E4",env=env,capture_output=True,text=True)
    s=p.stdout+p.stderr;n+=1;warn+=s.count('warning:')
    print(m,"exit",p.returncode,"seconds",round(time.time()-t,1),"warnings",s.count("warning:"),flush=True)
    for l in re.findall(r"'[^']+' (?:depends on axioms: \[[^\]]*\]|does not depend[^\n]*)",s):print('   ',' '.join(l.split()))
    if "-w" in os.environ.get("SHOW",""):print(s[:9000])
    if p.returncode:print(s[-3000:]);sys.exit(1)
for m in sys.argv[4:]:visit(m)
print('BUILT',n,'modules, warnings',warn,'seconds',round(time.time()-T,1))
