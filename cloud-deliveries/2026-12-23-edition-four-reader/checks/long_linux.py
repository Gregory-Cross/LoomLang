"""long_linux.py START.json NEW_FOLDER [--plant OLD NEW] : a long row of edition 4 on Linux, as far as Linux goes.
The rows come from long_rows.rows, the comparison from stream_compare.execute and row_tests, unchanged. Stand-ins: the evaluator is the Linux build (LOOM_EVALUATOR), the image is
made by gcc with the stand-ins of shim/, and the launcher is a class here. So the gate, the mapped image, the pinned compiler and the frozen evaluator aren't tested.
--plant changes one text of the unit program.c, or of the unit named before a colon, in the image alone. Exit 0 if each of the four runs passes its row."""
import contextlib,hashlib,json,os,subprocess,sys,threading,time
from pathlib import Path
import both
M=both.TREE/"compiler/m2"; sys.path[:0]=[str(M/"development"),str(M/"machine"),str(M)]
sys.set_int_max_str_digits(0); subprocess.CREATE_NO_WINDOW=0
import stream_compare_test as K, long_rows as L, a1_emit, compare
S=K.S; S.LONG=a1_emit.LONG
evaluator=dict(sha256=hashlib.sha256(Path(both.EVALUATOR).read_bytes()).hexdigest())
@contextlib.contextmanager
def reference(build,cwd,raw,observer):
    d=json.loads(raw); yield [both.EVALUATOR,d["batch"]+"/"+d["start"],observer,"program-stdin",str(len(raw))],dict(os.environ),dict(reference_executable=evaluator,executable=evaluator)
L.reference=reference
class Launcher(K.Launcher):
    def __init__(self,image,offer): self.image,self.offer=image,offer
    def run(self,plan,static,raw,observer,root,stream):
        rr,rw=os.pipe(); lr,lw=os.pipe()
        p=subprocess.Popen([str(self.image)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,pass_fds=(rw,lw),env={"PATH":"/usr/bin","LOOM_M1_READY":str(rw),"LOOM_M2_LIVE":str(lw),"LOOM_M2_CHALLENGE":"0"*32})
        os.close(rw); os.close(lw); err=[]; t=threading.Thread(target=lambda:err.append(p.stderr.read())); t.start()
        drain=stream.reader(p.stdout); drain.start(); p.stdin.write(self.offer); p.stdin.close(); drain.join(); p.stdout.close(); code=p.wait(); t.join(); live=os.read(lr,8192); os.close(rr); os.close(lr)
        b=L.bind; proc=dict(pid=p.pid); w=b(self.offer)
        return dict(status="ATTESTED",input_released=True,events=["verified-mapped-image"],process=proc,loaded=dict(process=proc),completed_process=proc,offered_wire=w,actual_child_stdin=dict(w,EOF=True,final=True),
            stdout=dict(drain.binding,final=True),stderr=dict(b(err[0]),final=True,text=err[0].decode()[:200]),exit=code,terminal_exit=code,gate=dict(decision="released",frame=w),
            capture=dict(launched=True,drainer_ran=True,early_close=False,digests_ok=True,exited_before_deadline=True,killed=False,exit=code,eof_before_deadline=True,eof=True,overflow=False,live_bytes=len(live),challenge="0"*32),
            live=dict(b(live),hex=live.hex(),error=None),environment=dict(LOOM_M2_CHALLENGE="0"*32),worker_stopped=dict.fromkeys(("ready","stdin","stdout","stderr"),True))
raw=Path(sys.argv[1]).read_bytes(); out=Path(sys.argv[2]); out.mkdir(); start=json.loads(raw); plant=None
if "--plant" in sys.argv:
    k=sys.argv.index("--plant"); u,_,o=sys.argv[k+1].rpartition("::"); plant=(u or "program.c",o,sys.argv[k+2])
began=time.time(); made,offers=L.rows(None,raw,10**10)
text="{\"claim\":\"What the reference evaluator prints for this start. No image had a part in it.\",\n\"rows\":[\n"+",\n".join(json.dumps(r,sort_keys=True) for r in made)+"\n]}\n"
(out/"CONTROLS.json").write_bytes(text.encode()); print(start["start"],"rows in %.0f s"%(time.time()-began),made[0]["stream"],"end",made[0]["end"],flush=True); bad=0
def one(row):
    observer,mode=row["observer"],row["build_mode"]; image=both.image(start,mode,plant); subject=a1_emit.prepare(raw,observer)[0]; t0=time.time()
    controls=text.encode(); spec=dict(answer=a1_emit.LONG,variant=row["variant"],observer=observer,mode=mode,plant=None,profile=row["profile"],source=L.bind(raw),expected=row["stream"],controls=L.bind(controls))
    full=a1_emit.expectations(spec,lambda i:controls)[0]; root=out/(observer+"-"+mode); root.mkdir()
    with reference(None,None,raw,observer) as (argv,env,rec):
        r=S.execute(Launcher(image,offers[observer]),compare,dict(subject=L.bind(subject),a1=spec),None,raw,observer,root,argv,env,3000,10**10,5_000_000)
    r["reference"]=rec; tests=S.row_tests(compare,full,r); first=r["first"]
    return f"{observer} {mode}: {r['conclusion']}, row {'passes' if all(tests.values()) else 'does not pass: '+'; '.join(k for k,v in tests.items() if not v)}, image exit {r['image'].get('exit')}, {time.time()-t0:.0f} s"+(f", first difference at record {first['index']} byte {first['byte']}, not counted: {first['not_counted']}" if first else "")+(f", missing: {r['missing_evidence']}" if r["missing_evidence"] and not first else ""),all(tests.values())
from concurrent.futures import ThreadPoolExecutor
for m in ("production","development"): both.image(start,m,plant)
S.DEPTH=64
with ThreadPoolExecutor(1) as ex:
    for line,ok in ex.map(one,made): print(line,flush=True); bad+=not ok
sys.exit(bool(bad))
