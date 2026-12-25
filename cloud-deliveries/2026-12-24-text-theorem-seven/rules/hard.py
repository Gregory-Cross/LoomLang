"""hard.py TRIAL : the patched runtime where no rule fits: every refused allocation, a full file after each line, and address/undefined/leak checks (gap.py's program)"""
import os, sys, json, collections, subprocess, re; os.environ["TREE"]="e4"; from pathlib import Path; sys.path[:0]=[sys.argv[1],str(Path(__file__).parent)]
import lab, gap
docs=[gap.gap(2,"other"),gap.gap(0,"nat"),gap.gap(1,"unit")]; n=collections.Counter()
f=lab.image(docs[0],harness=False)
# refused storage: LD_PRELOAD that refuses the k-th request of malloc, calloc or realloc
so=lab.WORK/"refuse.so"; src=lab.WORK/"refuse.c"
src.write_text('''#define _GNU_SOURCE
#include <stdlib.h>
#include <dlfcn.h>
extern void *__libc_malloc(size_t),*__libc_calloc(size_t,size_t),*__libc_realloc(void*,size_t);
static long at=-1,n; static int no(void){ if(at==-1){ const char*s=getenv("REFUSE"); at=s?atol(s):0; } return ++n==at; }
void *malloc(size_t a){ return no()?0:__libc_malloc(a); } void *calloc(size_t a,size_t b){ return no()?0:__libc_calloc(a,b); } void *realloc(void*p,size_t a){ return no()?0:__libc_realloc(p,a); }
''')
subprocess.run(["gcc","-shared","-fPIC","-O1",str(src),"-o",str(so)],check=True)
def go(d,**env):
    r,w=os.pipe(); a,b=os.pipe(); wire=lab.a1_emit.prepare(lab.raw(d),"ordinary")[1]
    out=env.pop("out",None)
    p=subprocess.run([str(f)],input=wire,stdout=out or subprocess.PIPE,stderr=subprocess.PIPE,pass_fds=(w,b),env=dict(LOOM_M1_READY=str(w),LOOM_M2_LIVE=str(b),LOOM_M2_CHALLENGE="0"*32,**env),timeout=60)
    for x in (r,w,a,b): os.close(x)
    return p
for i,d in enumerate(docs):
    full=go(d); assert full.returncode==0 and b'"failure":{"held"' in full.stdout
    row=0
    for k in range(1,3000):
        p=go(d,LD_PRELOAD=str(so),REFUSE=str(k)); whole=p.stdout==full.stdout
        n["storage: exit %d, %s, %s"%(p.returncode,"whole" if whole else "beginning" if full.stdout.startswith(p.stdout) else "ends in another line: "+",".join(sorted((json.loads(p.stdout.splitlines()[-1]).get("projection") or {}))),p.stderr.decode().strip().splitlines()[-1:] )]+=1
        row=row+1 if whole and p.returncode==0 else 0
        if row==60: break
print("requests refused, one in each run: about",k-60)
import resource
for i,d in enumerate(docs): # a file of limited size: the record breaks off in each line
    full=go(d).stdout; at=0
    for l in full.splitlines(True):
        lim=at+len(l)//2; at+=len(l); q=lab.WORK/"full.out"
        with open(q,"wb") as h:
            r,w=os.pipe(); a,b=os.pipe(); wire=lab.a1_emit.prepare(lab.raw(d),"ordinary")[1]
            import signal
            p=subprocess.run([str(f)],input=wire,stdout=h,stderr=subprocess.PIPE,pass_fds=(w,b),preexec_fn=lambda:(signal.signal(signal.SIGXFSZ,signal.SIG_IGN),resource.setrlimit(resource.RLIMIT_FSIZE,(lim,lim))),env=dict(LOOM_M1_READY=str(w),LOOM_M2_LIVE=str(b),LOOM_M2_CHALLENGE="0"*32),timeout=60)
            for x in (r,w,a,b): os.close(x)
        got=q.read_bytes(); n["full file: exit %d, %s, %s"%(p.returncode,"beginning" if full.startswith(got) and got!=full else "OTHER",p.stderr.decode().strip().splitlines()[-1:])]+=1
u=lab.bundle(docs[0],64); D=lab.WORK/"san"; D.mkdir(exist_ok=True)
for k,v in u.items(): (D/k).write_bytes(v)
r=subprocess.run(["gcc",*[x for x in lab.c_forms.FLAGS if not x.startswith("-O")],"-Wno-error","-O1","-g","-fsanitize=address,undefined","-isystem",lab.SHIM,*sorted(k for k in u if k.endswith(".c")),"-o","san"],cwd=D,capture_output=True,text=True); assert r.returncode==0,r.stderr[-2000:]
f=D/"san"
for d in docs+[gap.gap(3,"nat"),gap.gap(2,"zero")]:
    for w in range(0,40): p=go(lab.grant(d,w)); n["sanitizers: exit %d%s"%(p.returncode," COMPLAINT "+p.stderr.decode()[-300:] if b"Sanitizer" in p.stderr or b"runtime error" in p.stderr else "")]+=1
for k,v in sorted(n.items()): print(v,k)
