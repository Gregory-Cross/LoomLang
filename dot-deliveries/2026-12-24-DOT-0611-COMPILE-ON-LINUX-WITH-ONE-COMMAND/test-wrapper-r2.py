"""Synthetic byte-stream/control-only tests, no altered compiler C."""
import pathlib,importlib.util,sys,json,subprocess,tempfile,time
HERE=pathlib.Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('wrapper',HERE/'compile-linux-r2.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
P=b'{"kind":"public-projection","projection":{"result":2}}\n'
E=b'{"kind":"synthetic-event"}\n'
def fake(data,status=0,err=b'',sleep=0,close=False):
 code='import os,time,sys; os.write(1,'+repr(data)+'); os.write(2,'+repr(err)+'); '
 if close:code+='os.close(1); os.close(2); '
 code+='time.sleep('+repr(sleep)+'); sys.exit('+str(status)+')'
 return subprocess.Popen([sys.executable,'-I','-c',code],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=m.cap)
def test(id,a,b,pred,first=None,seconds=2):
 def go(n):return fake(*(a if n=='reference' else b))
 r=m.streams(go,True,seconds,m.BYTES);ok=r['status']==pred
 if first:ok=ok and r['first_difference'] and r['first_difference']['kind']==first
 print(json.dumps(dict(id=id,predicted=pred,observed=r['status'],compared_bytes=r['compared_bytes'],first=r['first_difference'],pass_=bool(ok))),flush=True);assert ok
test('healthy',(E+P,),(E+P,),'MATCH')
test('recognized-refusals',(b'',2,b'refused: example\n'),(b'',2,b'document: example\n'),'MATCHED_REFUSAL')
test('early-end',(E+P,),(E,),'DIFFERENCE','early-end')
test('zero-compare',(b'',),(b'',),'INCOMPLETE')
test('different-byte',(P,),(P.replace(b':2',b':3'),),'DIFFERENCE','byte-difference')
test('wrong-exit',(P,),(P,3),'INCOMPLETE')
test('unrecognized-refusal',(b'',2,b'error\n'),(b'',2,b'error\n'),'INCOMPLETE')
with tempfile.TemporaryDirectory() as t:
 p=pathlib.Path(t)/'p';p.write_bytes(b'changed')
 try:m.bind(p,dict(path='p',bytes=7,sha256=m.H(b'correct')));ok=False
 except ValueError:ok=True
 print(json.dumps(dict(id='source-binding',pass_=ok)));assert ok
test('partial-mismatch',(b'prefix\nX',0,b'',1),(b'prefix\nY',0,b'',1),'INCOMPLETE','byte-difference',.2)
test('closed-pipes-timeout',(b'',0,b'',1,True),(b'',0,b'',1,True),'INCOMPLETE',seconds=.2)
