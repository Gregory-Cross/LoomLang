"""Largest admitted text named in frozen panel; timing of parsed/check/model/printer.
No record content persisted."""
import sys,pathlib,json,time,hashlib,subprocess,tempfile,resource
import panel0553,reader,static_plus,machine
q=panel0553.root;ev=pathlib.Path(sys.argv[3]).resolve();p=q/'compiler/m2/editions/E3/tests/documents/wide-numbers-through-branches-and-calls-3.json';raw=p.read_bytes()[:-1];d=json.loads(raw);b=panel0553.a1_emit.emit(raw,'production')[0];t=time.monotonic();m=static_plus.check(reader.read(b,d),d);parse=time.monotonic()-t;t=time.monotonic();ma=machine.Machine(m,d);_,end,sample,n=ma.run();dt=time.monotonic()-t
print('text bytes',len(b),'SHA',hashlib.sha256(b).hexdigest(),'parse+static',round(parse,6),'model',round(dt,6),'macro steps',n,flush=True)
for o in ('ordinary','linked-exact'):
 t=time.monotonic();pred=ma.printer.render(o,end,sample);prt=time.monotonic()-t;t=time.monotonic()
 with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
  a=subprocess.run([str(ev),d['batch']+'/'+d['start'],o,'program-stdin',str(len(raw))],input=raw,stdout=f,stderr=e,timeout=20,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000)));f.seek(0);real=f.read();e.seek(0);err=e.read();rt=time.monotonic()-t
 print(o,'printer seconds',round(prt,6),'reference seconds',round(rt,6),'bytes',len(real),'whole exact',a.returncode==0 and not err and pred==real,flush=True)
