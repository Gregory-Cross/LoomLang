"""Bounded author-side cross-check; an existing Linux C compiler suffices."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile

pin = "59ef6266349dd11985c4d234f4d8b16f2762df45"
root = Path(sys.argv[1]).resolve()
stage = Path(__file__).resolve().parents[1]
assert subprocess.check_output(["git", "-C", root, "rev-parse", "HEAD"], text=True).strip() == pin
ref = root / "compiler/m2/runtime"
dev = root / "compiler/m2/development"
seed = stage / "tests/seed.c"
post = stage / "postimage"
def command(parts, **kw):
    return subprocess.run(parts, check=True, timeout=30, **kw)
def asset(f):
    return subprocess.check_output(["git", "-C", root, "show", f"{pin}:{f}"])
def verify_base(f):
    assert (root/f).read_bytes()==asset(f),f
for f in ["compiler/m2/runtime/a1_nat.c","compiler/m2/runtime/m1_nat.c",
          "compiler/m2/runtime/a1.h","compiler/m2/development/a1_differential.py"]:
    verify_base(f)
spec=importlib.util.spec_from_file_location("oracle",dev/"a1_differential.py")
oracle=importlib.util.module_from_spec(spec)
spec.loader.exec_module(oracle)
pairs=[(0,0),(1,0),(0,1),(1,1),(6,3),(3,6),((1<<32)-1,1),
       (1<<32,1),(1<<64,1),((1<<97)-1,(1<<33)+1),((1<<512)-1,1),(1,(1<<512)-1)]
inp="".join(f"{a} {b}\n" for a,b in pairs).encode()
expected=[oracle.expected(a,b,add) for a,b in pairs for add in (True,False)]

with tempfile.TemporaryDirectory(prefix="loom-0086-") as tmp:
    t=Path(tmp)
    # Only controls for two I/O mode calls; no Windows send API is substituted.
    (t/"io.h").write_text("int _fileno(FILE *);\nint _setmode(int,int);\n#ifndef _O_BINARY\n#define _O_BINARY 0\n#endif\n")
    flags=["-std=c11","-Wall","-Wextra","-Werror","-O2","-I",ref,"-I",t]
    runtime="compiler/m2/runtime/a1_runtime.c"
    trace="compiler/m2/development/a1_differential.c"
    (t/"base_seed.c").write_bytes(asset(runtime))
    (t/"base_trace.c").write_bytes(asset(trace))
    arithmetic=ref/"a1_nat.c"
    fault=b"a1_bit(ctx,pos,i,v);"
    data=arithmetic.read_bytes()
    assert data.count(fault)==1
    (t/"witness_flip.c").write_bytes(data.replace(fault,b"a1_bit(ctx,pos,i,v ^ 1u);"))
    for mode in ("base","patch"):
        target=t/"seed_test"
        subject=t/"base_seed.c" if mode=="base" else post/runtime
        flags_seed=[*flags,"-DLOOM_A1=1","-DA1_DEVELOPMENT=1"]
        for source in (subject,ref/"m1_nat.c"):
            command(["cc",*flags_seed,"-Dcalloc=desk_calloc","-Dfree=desk_free","-c",source,
                     "-o",t/f"{source.stem}.o"])
        command(["cc",*flags_seed,seed,t/f"{subject.stem}.o",t/"m1_nat.o",arithmetic,"-o",target])
        result=command([target],capture_output=True,text=True)
        assert result.stderr==""
        lines=result.stdout.splitlines()
        assert lines[:5]==["healthy 0 DONE 1 0 1 1 -","duplicate 0 INVALID 0 0 1 1 catalogue",
                           "invalid 0 INVALID 0 0 1 1 catalogue","dangling 0 INVALID 0 0 0 0 catalogue",
                           "unadmitted 0 REPORT 0 1 0 0 -"],lines
        assert len(lines)==13
        status,reason=("INCOMPLETE","catalogue storage") if mode=="patch" else ("INVALID","catalogue")
        for i,line in enumerate(lines[5:],1):
            retained=0 if i<=5 else 1
            assert line==f"allocation {i} {status} 0 0 {retained} {retained} {reason}",line
        print(f"{mode} seed: 5 boundaries unchanged, 8 deterministic allocation events -> {status}.")
        print(f"{mode} seed: allocator census empty, paired counts match; arms 6–8 released an already installed pool entry.")
        observer=t/"base_trace.c" if mode=="base" else post/trace
        for kind,unit in (("exact",arithmetic),("witness-only flip",t/"witness_flip.c")):
            target=t/"arithmetic"
            command(["cc",*flags,observer,unit,ref/"m1_nat.c","-o",target])
            got=subprocess.run([target],input=inp,capture_output=True,timeout=5)
            assert got.stderr==b""
            if (mode,kind)==("patch","witness-only flip"):
                assert got.returncode==2 and got.stdout==b""
                print("patch witness-only flip: refused the first zero+zero row")
            else:
                assert got.returncode==0
                assert [tuple(map(int,line.split())) for line in got.stdout.splitlines()]==expected
                print(f"{mode} {kind}: {len(expected)} arithmetic rows accepted (exact Python value/width/quote oracle).")
