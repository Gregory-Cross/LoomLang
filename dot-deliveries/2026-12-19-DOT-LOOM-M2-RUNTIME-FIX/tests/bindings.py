"""Check four named bundle rebindings and no change to tracked frozen files."""
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root=Path(sys.argv[1]).resolve()
stage=Path(__file__).resolve().parents[1]
pin="59ef6266349dd11985c4d234f4d8b16f2762df45"
assert subprocess.check_output(["git","-C",root,"rev-parse","HEAD"],text=True).strip()==pin
m2=root/"compiler/m2"
sys.path[:0]=[str(m2/"machine"),str(m2/"development")]
import a1_bundle
import a1_recording
assert Path(a1_bundle.__file__).resolve()==m2/"machine/a1_bundle.py"
assert Path(a1_recording.__file__).resolve()==m2/"development/a1_recording.py"
runtime="compiler/m2/runtime/a1_runtime.c"
variants=[
    ("batch-A","AG01","production",None,False),
    ("batch-A","AG01","development",None,False),
    ("batch-B","CB1","production",None,False),
    ("batch-A","AG01","development","A13",True),
]
with tempfile.TemporaryDirectory(prefix="loom-0086-bind-") as w:
    dest=Path(w)
    # Both directories contain only pinned runtime bytes, except the named postimage.
    for side in ("base","patch"):
        d=dest/side
        (d/"runtime").mkdir(parents=True)
        (d/"integration").mkdir()
        for f in [*a1_bundle.HEADERS,*a1_bundle.UNITS.values()]:
            p=(m2/"runtime"/f).resolve()
            assert p.is_relative_to(m2)
            target=d/p.relative_to(m2)
            b=subprocess.check_output(["git","-C",root,"show",f"{pin}:{p.relative_to(root)}"])
            target.write_bytes((stage/"postimage"/runtime).read_bytes()
                               if side=="patch" and str(p.relative_to(root))==runtime else b)
    for batch,stem,mode,plant,diagnostic in variants:
        helper_raw=(m2/"frozen/A1"/batch/"starts"/(stem+".json")).read_bytes()
        pairs=[]
        for side in ("base","patch"):
            a1_bundle.ROOT=dest/side
            raw, meta=a1_bundle.bundle(helper_raw,mode,plant,0 if mode=="production" else 128)
            if diagnostic:
                raw=a1_recording.instrument(raw,meta)
            pairs.append((raw,meta))
        first,second=pairs
        assert set(first[0])==set(second[0])
        assert [f for f in first[0] if first[0][f]!=second[0][f]]==["m1_runtime.c"]
        assert {k:v for k,v in first[1].items() if k!="sources"} == {
            k:v for k,v in second[1].items() if k!="sources"}
        assert [f for f in first[1]["sources"]
                if first[1]["sources"][f]!=second[1]["sources"][f]]==["m1_runtime.c"]
        print(f"{batch}/{stem} {mode} {plant or 'regular'}: only m1_runtime.c unit changes; expected bindings require a fresh plan.")
for path in ("compiler/m2/frozen","compiler/m2/editions","compiler/m2/runtime/m1_records.c",
             "compiler/m2/runtime/live.c","compiler/m2/compare.py","compiler/m2/machine/production_profile.py"):
    assert subprocess.run(["git","-C",root,"diff","--quiet",pin,"--",path]).returncode==0,path
print("Frozen source, streams, tables, E1/E2 descriptors, and legacy G2 runtime/comparer/pin definitions unmodified.")
samples=list((m2/"frozen/A1").rglob("*.stderr"))
assert len(samples)==324 and not any(b"catalogue" in p.read_bytes() for p in samples)
print("324 tracked A-1 stderr suffix files scanned including empty suffixes: no catalogue diagnostic.")
