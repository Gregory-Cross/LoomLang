import os,pathlib,re,subprocess,sys
W=pathlib.Path(sys.argv[1]);LEAN=sys.argv[2];lock=sys.argv[3]; root=W/'reference/lean'
out=W/'olean';seen=set()
def build(mod):
    if mod in seen:return
    seen.add(mod)
    tgt=out / pathlib.Path(*mod.split('.')).with_suffix('.olean')
    if tgt.is_file(): print(mod,'already freshly staged',flush=True);return
    files=[(r,r / pathlib.Path(*mod.split('.')).with_suffix('.lean')) for r in (root/'E3',root/'E3-shelf',root/'E4',root/'E4-shelf')]
    files=[(r,p) for r,p in files if p.is_file()]
    if not files:
        if mod.split('.')[0] not in ('Lean','Init','Std'):raise RuntimeError(mod)
        return
    base,p=files[0]
    for m in re.findall(r'^import ([\w.]+)',p.read_text(),re.M): build(m)
    tgt.parent.mkdir(parents=True,exist_ok=True)
    cmd=['flock','-w','180','-x',lock,'timeout','140s',LEAN,'-j1','-s65536','-o',str(tgt),str(p.relative_to(base))]
    r=subprocess.run(cmd,cwd=base,env={**os.environ,'LEAN_PATH':str(out),'LEAN_NUM_THREADS':'1'},capture_output=True,text=True)
    print(mod,'exit',r.returncode,flush=True)
    if r.returncode: print(r.stdout[-2500:]+r.stderr[-700:]);sys.exit(1)
for mod in sys.argv[4:]:build(mod)
