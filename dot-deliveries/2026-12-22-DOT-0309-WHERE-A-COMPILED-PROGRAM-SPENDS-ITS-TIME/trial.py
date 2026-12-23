"""Measured scratch change: bulk append a string with no escaping needed.
No source repository files altered. All file captures exact compared.
"""
import argparse,pathlib,sys,json,time,fcntl,hashlib,difflib
from driver import make_image,one_run,files_equal,run_child,append,docs
P=pathlib.Path
ANCHOR=b'    for (const unsigned char *p = (const unsigned char *)s; *p; ++p) {'
INSERT=br'''    /* Scratch ordinary-lane trial: unchanged JSON escaping bytes. */
    const unsigned char *first = (const unsigned char *)s;
    const unsigned char *end = first;
    while (*end >= 32 && *end != '"' && *end != '\\') ++end;
    if (!*end) {
        append(l, s, (size_t)(end - first));
        put(l, "\"");
        return;
    }
'''
def transform(b):
    assert b.count(ANCHOR)==1
    return b.replace(ANCHOR,INSERT+ANCHOR)
def main():
    ap=argparse.ArgumentParser()
    for x in ('root','panel','work','includes','reference'):ap.add_argument('--'+x,type=P,required=True)
    ap.add_argument('--lock',required=True);ap.add_argument('--patch-only',action='store_true')
    a=ap.parse_args()
    for x in ('root','panel','work','includes','reference'):setattr(a,x,getattr(a,x).resolve())
    a.lock=str(P(a.lock).resolve());a.buildlog=a.work/'BUILD.jsonl'
    source=a.root/'compiler/m2/runtime/a1_records.c'
    old=source.read_bytes();new=transform(old)
    patch=P(__file__).resolve().parent/'TRIAL.patch'
    change=''.join(difflib.unified_diff(old.decode().splitlines(keepends=True),new.decode().splitlines(keepends=True),fromfile='a/compiler/m2/runtime/a1_records.c',tofile='b/compiler/m2/runtime/a1_records.c'))
    if a.patch_only:
        patch.write_text(change);return
    assert patch.read_text()==change,'frozen patch drift'
    gates={r['id']:r for r in map(json.loads,(a.work/'GATE.jsonl').read_text().splitlines())}
    assert all(r['agree'] for r in gates.values()) and len(gates)==20
    # Build all trial images, exact compare one full execution of each to
    # the earlier reference. Do not time gains unless all byte checks pass.
    for d in docs(a.panel):
        p=a.work/d.stem;cwd=p/'trial';cwd.mkdir(exist_ok=True)
        img,offer=make_image(d.read_bytes(),'trial',a.root,p,a.includes,a.lock,a.buildlog,('m1_records.c',transform))
        out=cwd/'gate.jsonl'
        met=run_child(img,offer,out,cwd/'gate.err',cwd,lock=a.lock)
        match=met['exit']==0 and not met['stderr'] and met['ready']=='R' and not met['cap'] and files_equal(p/'reference.jsonl',out)
        append(a.work/'TRIAL-GATE.jsonl',dict(id=d.stem,agree=match,met=met,patch=hashlib.sha256(patch.read_bytes()).hexdigest(),image=hashlib.sha256(img.read_bytes()).hexdigest()))
        print('TRIAL GATE',d.stem,match,flush=True)
        if not match:return
    # Trial 5 repeats each; extra paired alternation (same lock segment) at
    # large sizes to distinguish temporal noise from changes.
    from benchgen import SIZES
    group=None;begun=0.0
    def acquire():
        nonlocal group,begun
        if group is None or time.monotonic()-begun>=5:
            if group is not None:group.close()
            group=open(a.lock,'a');fcntl.flock(group,fcntl.LOCK_EX);begun=time.monotonic()
    try:
        for d in docs(a.panel):
            p=a.work/d.stem
            for i in range(5):
                acquire();m=one_run(d,p,a,'trial','file',i,held=True)
                print('TRIAL TIME',d.stem,i,round(m['seconds'],5),m['healthy'],flush=True)
                if not m['healthy']:return
            if int(d.stem.rsplit('-',1)[-1])==SIZES[d.stem.split('-')[0]][-1]:
                for i in range(10,15):
                    for v in (('normal','trial') if i%2==0 else ('trial','normal')):
                        acquire();m=one_run(d,p,a,v,'file',i,held=True)
                        print('PAIRED',d.stem,v,i,round(m['seconds'],5),m['healthy'],flush=True)
                        if not m['healthy']:return
    finally:
        if group is not None:group.close()
if __name__=='__main__':main()
