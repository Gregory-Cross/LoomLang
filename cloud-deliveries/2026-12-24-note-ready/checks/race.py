"""race.py TREE NEW_FOLDER ENDLESS_START.json    ends the command 60 times just when its program has started. How many programs go on alone? (big.json of the kept test is such a start)"""
import sys,os,subprocess,time,pathlib,importlib.util,signal
tree,T,ev=sys.argv[1:]; T=pathlib.Path(T); T.mkdir()
code="""
import sys,importlib.util,pathlib,signal
s=importlib.util.spec_from_file_location('rn',sys.argv[1]+'/compiler/run-note.py'); rn=importlib.util.module_from_spec(s); s.loader.exec_module(rn)
signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
f=pathlib.Path(sys.argv[2]); raw=pathlib.Path(sys.argv[3]).read_bytes()
if not f.exists(): rn.lc.build(raw,f,note=True); (f/'open-calls').write_text('64')
else: rn.note_of(f,raw,pathlib.Path(sys.argv[4]),seconds=8)
"""
big=ev; f=T/"p"; subprocess.run([sys.executable,"-c",code,tree,f,big,T/"n"],check=True)
def pids():
    out=[]
    for c in pathlib.Path("/proc").glob("[0-9]*"):
        try:
            if os.readlink(c/"exe")==str(f/"program"): out.append(int(c.name))
        except OSError: pass
    return out
left=0
for i in range(60):
    q=subprocess.Popen([sys.executable,"-c",code,tree,f,big,T/"n"],stdout=-3,stderr=-3)
    while not pids(): pass
    q.terminate(); q.wait(); time.sleep(.05); l=pids()
    if l: left+=1; [os.kill(p,9) for p in l]; time.sleep(.02)
print("programs left running:",left,"of 60")
