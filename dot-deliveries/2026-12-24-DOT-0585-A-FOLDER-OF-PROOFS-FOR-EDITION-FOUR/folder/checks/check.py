#!/usr/bin/env python3
"""Read-only sibling sources; fresh isolated Lean output, bounded Linux check."""
import argparse, contextlib, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
import fcntl, resource

HERE=Path(__file__).resolve().parents[1]
ROOT=HERE.parent
ROOTS=[ROOT/x for x in ("E3","E3-shelf","E4","E4-shelf")]
FORBIDDEN=re.compile(r"\b(?:sorry|admit|axiom|native_decide|skipKernelTC|implemented_by|extern|csimp|unsafe)\b")
def code_text(s):
    # Strip nested Lean comments and strings; preserve word boundaries.
    out=[];i=0;depth=0
    while i<len(s):
        if depth:
            if s.startswith("/-",i):depth+=1;i+=2
            elif s.startswith("-/",i):depth-=1;i+=2
            else:i+=1
        elif s.startswith("/-",i):out.append(" ");depth=1;i+=2
        elif s.startswith("--",i):
            j=s.find("\n",i);i=len(s) if j<0 else j
        elif s[i]=='"':
            out.append(" ");i+=1
            while i<len(s):
                if s[i]=='\\':i+=2
                elif s[i]=='"':i+=1;break
                else:i+=1
        else:out.append(s[i]);i+=1
    if depth:raise ValueError("unterminated Lean comment")
    return "".join(out)
def bad_proof(s):return FORBIDDEN.search(code_text(s))
def digest(b):return hashlib.sha256(b).hexdigest()
def pins():
    p=json.loads((HERE/"pins.json").read_text())
    listed=set()
    for row in p["files"]:
        rel=Path(row["path"]);f=(ROOT/rel).resolve()
        if f==ROOT or ROOT not in f.parents or str(rel).startswith("/") or rel.parts[0] not in [x.name for x in ROOTS]:raise ValueError("bad pin path")
        if rel.as_posix() in listed:raise ValueError("duplicate pin")
        listed.add(rel.as_posix())
        b=f.read_bytes()
        if len(b)!=row["bytes"] or digest(b)!=row["sha256"]:raise ValueError("pin mismatch "+rel.as_posix())
    actual={f.relative_to(ROOT).as_posix() for p in ROOTS for f in p.rglob("*.lean") if ".lake" not in f.parts}
    if not actual<=listed:raise ValueError("unpinned Lean sources "+str(actual-listed))
    pkg={f.relative_to(ROOT).as_posix() for f in HERE.rglob("*") if f.is_file() and "__pycache__" not in f.parts and ".lake" not in f.parts and f.name!="pins.json"}
    if not pkg<=listed:raise ValueError("unpinned package files "+str(pkg-listed))
    print("pins:",len(listed),"exact files; all Lean sources pinned",flush=True)

@contextlib.contextmanager
def slot(path):
    if path is None:
        yield;return
    with open(path,"a+b") as f:
        start=time.monotonic()
        while True:
            try:fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB);break
            except BlockingIOError:
                if time.monotonic()-start>180:raise TimeoutError("shared slot wait cap")
                time.sleep(.1)
        try:yield
        finally:fcntl.flock(f,fcntl.LOCK_UN)
def cap():
    resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3))
class Build:
    def __init__(self,lean,work,lock):
        self.lean=Path(lean).resolve();self.work=Path(work);self.obj=self.work/"olean"
        self.obj.mkdir(parents=True);self.lock=lock;self.done=set();self.order=[]
        self.env={**os.environ,"LEAN_PATH":str(self.obj),"PATH":str(self.lean.parent)+os.pathsep+os.environ["PATH"],"LEAN_NUM_THREADS":"1"}
    def run(self,args,extra=None,positive=True,seconds=120,stdin=None,label=None):
        env=self.env.copy()
        if extra:env.update(extra)
        t=time.monotonic()
        try:
            with slot(self.lock):
                p=subprocess.run(list(map(str,args)),input=stdin,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,cwd=HERE,env=env,timeout=seconds,preexec_fn=cap)
        except subprocess.TimeoutExpired as e:
            print("TIMEOUT",label or Path(args[0]).name,flush=True);raise
        s=p.stdout.decode("utf-8",errors="replace")
        elapsed=time.monotonic()-t
        if label:print(label,"exit",p.returncode,"seconds",round(elapsed,3),flush=True)
        if positive and (p.returncode or re.search(r"\bwarning:",s)):
            print(s[-12000:]);raise RuntimeError("build/check failed or warned")
        return p.returncode,s,p.stdout
    def find(self,m):
        fs=[p/(m.replace(".","/")+".lean") for p in ROOTS]
        hits=[f for f in fs if f.is_file()]
        if len(hits)>1:raise ValueError("multiple source modules "+m)
        if not hits:
            if m.split(".")[0] in ("Init","Lean","Std"):return None
            raise ValueError("missing module "+m)
        return hits[0]
    def visit(self,m):
        if m in self.done:return
        f=self.find(m)
        if f is None:return
        for line in f.read_text().splitlines():
            if line.startswith("import "):
                for dep in line.split()[1:]:self.visit(dep)
        o=self.obj/(m.replace(".","/")+".olean");o.parent.mkdir(parents=True,exist_ok=True)
        root=next(r for r in ROOTS if r in f.parents)
        _,s,_=self.run([self.lean,"-j1","-s65536","--root="+str(root),f,"-o",o],label=m)
        for line in s.splitlines():
            if "depends on axioms" in line:print(line)
        self.done.add(m);self.order.append(m)
    def script(self,f,extra=None,positive=True,label=None):
        return self.run([self.lean,"-j1","-s65536","--root="+str(f.parent),f],extra,positive,label=label)
    def dump(self,n,extra=None):
        p=self.work/("Dump"+n+".lean")
        m="Shelf4.Prime.Program" if n=="08" else "Shelf4.Pell.Program"
        target="Generated.program" if n=="08" else "PellGenerated.program"
        p.write_text("import "+m+"\nopen LoomE4\n"+(HERE/"checks/Printer.inc").read_text()+"\ndef main : IO Unit := IO.print (Dump.program "+target+")\n")
        _,_,raw=self.run([self.lean,"-j1","-s65536","--run",p],extra,label="dump "+n)
        return raw
    def expected(self,n):
        _,_,raw=self.run([sys.executable,"-B",HERE/"checks/read_json.py",HERE/"data"/("program-"+n+".json")],label="independent JSON "+n)
        return raw
    def check(self):
        started=time.monotonic()
        _,version,_=self.run([self.lean,"--version"],label="Lean version")
        if "version 4.34.0," not in version:raise ValueError("requires Lean4.34.0")
        print(version.strip())
        self.visit("Shelf4")
        own={".".join(f.relative_to(HERE).with_suffix("").parts) for f in HERE.glob("Shelf4/**/*.lean")}|{"Shelf4"}
        if not own<=self.done:raise ValueError("unbuilt proof modules "+str(own-self.done))
        for name in ("Statements","Audit"):
            _,s,_=self.script(HERE/"checks"/(name+".lean"),label=name);print(s.strip())
        for n in ("08","10"):
            a,b=self.dump(n),self.expected(n)
            if a!=b:raise ValueError("different theorem program "+n)
            print("program",n,"exact",len(a),"bytes",digest(a),flush=True)
        print("fresh build+audit+program identity",len(self.order),"modules",round(time.monotonic()-started,3),"s",flush=True)
        checker=self.lean.with_name("leanchecker")
        if not checker.exists():raise FileNotFoundError("leanchecker")
        # Recheck the new folder modules, not merely the exported statements.
        mods=[m for m in self.order if m=="Shelf4" or m.startswith("Shelf4.")]
        _,s,_=self.run([checker,"-j1","-s65536","--verbose","Shelf4"],label="kernel re-read",seconds=120)
        print(s[-4000:])
        seen={line.removeprefix("replaying ") for line in s.splitlines() if line.startswith("replaying ")}
        if seen!=set(mods):raise ValueError("kernel re-read module set mismatch")
        print("kernel re-read:",len(mods),"modules passed",flush=True)

def main():
    a=argparse.ArgumentParser();a.add_argument("--lean",required=True);a.add_argument("--faults",action="store_true");a.add_argument("--keep",action="store_true");a.add_argument("--lock");args=a.parse_args()
    pins()
    for f in [HERE/"Shelf4.lean",*HERE.glob("Shelf4/**/*.lean")]:
        if bad_proof(f.read_text()):raise ValueError("proof bypass token "+f.name)
    w=Path(tempfile.mkdtemp(prefix="loom-e4-shelf-"))
    try:
        b=Build(args.lean,w,args.lock);b.check()
        if args.faults:
            from faults import faults
            faults(b)
    finally:
        if args.keep:print("scratch kept",w)
        else:shutil.rmtree(w)
if __name__=="__main__":main()
