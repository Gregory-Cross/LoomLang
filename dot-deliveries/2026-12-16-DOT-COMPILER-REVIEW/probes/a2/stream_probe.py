"""M1 launcher unit control: real drain/receipt logic; mock platform, process and streams. No Windows test."""
import ast, contextlib, hashlib, io, json, sys, tempfile, threading, time
from pathlib import Path
from types import SimpleNamespace as Obj
root = Path(sys.argv[1]).resolve() / "compiler/m1/machine"
sys.path.insert(0,str(root))
from image import GateError, agree, digest, frontier, require
from wire import binding

src = root / "launcher.py"
names = {"Drainer","prepared_input","join_worker","close_stream","record_failure","final_receipt","run","run_child"}
nodes = [n for n in ast.parse(src.read_bytes()).body
         if getattr(n,"name",None) in names or (isinstance(n,ast.Assign) and n.targets[0].id in ("LIMIT","INTERVAL"))]
assert len(nodes)==len(names)+2
unit = compile(ast.Module(nodes, type_ignores=[]),str(src),"exec")

def trial(fault):
    exceptions = []
    class Reader(io.BytesIO):
        observed_eof = False
        def read(self,n):
            deadline=time.monotonic()+2
            while not child.stdin.closed and time.monotonic() < deadline:
                time.sleep(.001)
            assert child.stdin.closed
            if self.tell()==1 and fault:
                raise fault("synthetic read failure")
            block=super().read(1)
            if block == b"": self.observed_eof=True
            return block
    child = Obj(stdin=io.BytesIO(),stdout=Reader(b"7\n"),stderr=io.BytesIO(),returncode=0,
                poll=lambda: 0 if child.stdin.closed else None, wait=lambda *_:0)
    env=dict(globals(),
        locked_image=lambda _:contextlib.nullcontext((b"",{})),
        msvcrt=Obj(get_osfhandle=lambda _:99),
        os=Obj(pipe=lambda:(1,2),fdopen=lambda fd,*a,**kw:io.BytesIO(b"R" if fd==1 else b""),
               set_handle_inheritable=lambda *_:None),
        subprocess=Obj(STARTUPINFO=Obj, Popen=lambda *a,**kw: child, PIPE=None, CREATE_NO_WINDOW=0, TimeoutExpired=TimeoutError),
        process_identity=lambda _: {}, attest=lambda *_: {"modules":[],"main_file":{"file_identity":{}},"process":{}})
    exec(unit,env)
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as local:
        plan={"input_transport":"fixture-ascii-digit-0-4","ready_protocol":"inherited-pipe-R-then-block-on-stdin",
              "image":{"path":str(Path(local)/"mock"),"sha256":digest(b"")},"system_modules":{},"subject_environment":{}}
        static={"status":"MATCH","image_sha256":digest(b"")}
        orig=threading.excepthook
        try:
            threading.excepthook=lambda exc:exceptions.append(exc.exc_type.__name__)
            r=env["run"](plan,static,b"2","fixture",Path(local)/"child")
        finally:
            threading.excepthook=orig
    return {"fault":fault.__name__ if fault else "none","stdout_eof":child.stdout.observed_eof,
            "status":r["status"],"stdout":{k:r["stdout"][k] for k in ("hex","error","capped","final")},
            "uncaught":exceptions,"capture_complete":"capture-complete" in r["events"]}
print(json.dumps([trial(f) for f in (None,OSError,MemoryError)],indent=2))
