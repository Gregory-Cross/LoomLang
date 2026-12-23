"""Nonbuilding benign controls, exact bound source test fixture."""
import copy,sys,pathlib,subprocess,tempfile,json
from unittest.mock import patch
p=pathlib.Path(sys.argv[1]).resolve();sys.path.insert(0,str(p))
import a1_emit,calls,resolution_capture_test as test
def key(d):return test.pack(d)
d=test.fixture()
# Existing successful direct writer and callback error are not recast as bad document.
with patch.object(calls,"edition",return_value="desk-only"):
 a=calls.emit(key(d),"development");seen=[]
 b=calls.emit_with_capture(key(d),"development",seen.append)
 assert a==b and len(seen)==1
 def callback(_):raise TypeError("external callback evidence")
 try:calls.emit_with_capture(key(d),"development",callback)
 except TypeError as e:assert type(e) is TypeError and str(e)=="external callback evidence"
 else:raise AssertionError("callback exception hidden")
 print("external callback stays TypeError; prior exact successful output remains")
# Candidate malformed docs fail before generated C. Direct prepare and both emit paths.
bad=copy.deepcopy(d);bad["context"]=None
for f in [lambda:a1_emit.prepare(key(bad),"ordinary"),lambda:a1_emit.emit(key(bad),"production"),lambda:calls.emit(key(bad),"production"),lambda:calls.emit_with_capture(key(bad),"development",lambda x:None)]:
 try:f()
 except a1_emit.DocumentRefusal as e:assert "/context" in str(e);print("located",str(e))
 else:raise AssertionError("failed shape accepted")
# start remains skeleton interface and old guard not imposed.
skeleton={"context":{"descriptors":{"profile":"b3-pair"}},"program":{"entry":"d","definitions":{}}}
assert a1_emit.start(key(skeleton))==skeleton
print("start skeleton unchanged")
# CLI catches only new refusal; no output directory created on this failed emit.
with tempfile.TemporaryDirectory(dir=".") as q:
 q=pathlib.Path(q);raw=q/"bad.json";raw.write_bytes(b"[]");out=q/"out"
 r=subprocess.run([sys.executable,"-B",str(p/"a1_bundle.py"),str(raw),str(out),"production"],capture_output=True,timeout=15)
 assert r.returncode==2 and not r.stdout and b"document root" in r.stderr and b"Traceback" not in r.stderr and not out.exists(),(r.returncode,r.stderr)
 print("CLI",r.returncode,r.stderr.decode().strip(),"no output directory")
# R1: ensure a built-in callback error, with no Python callback frame,
# cannot enter optional diagnostic path even if a future table is overbroad.
with patch.object(calls,"edition",return_value="desk-only"),patch.object(a1_emit,"_diagnostic_message",side_effect=AssertionError("diagnostic ran for callback")) as diag:
 try:calls.emit_with_capture(key(d),"development",{}.__getitem__)
 except (KeyError,TypeError) as e:assert type(e) in (KeyError,TypeError)
 else:raise AssertionError("unexpected builtin callback success")
 assert diag.call_count==0
 try:a1_emit.emit(key(d),"development",keep={}.__getitem__)
 except KeyError as e:assert type(e) is KeyError
 else:raise AssertionError("unexpected builtin keep success")
 assert diag.call_count==0
 print("builtin sink and keep preserve original errors, diagnostic not called")
with patch.object(a1_emit,"_diagnostic_message",side_effect=OSError("diagnostic unavailable")):
 try:a1_emit.prepare(b"[]","ordinary")
 except TypeError as e:assert type(e) is TypeError
 else:raise AssertionError("old error masked")
 print("diagnostic infrastructure error preserves old TypeError")
