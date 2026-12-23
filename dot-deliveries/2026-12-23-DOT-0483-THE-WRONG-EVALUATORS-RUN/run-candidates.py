"""External evaluator invocation, checking only result, total debit and selected entry.
Not the frozen conformance harness, no golden exact bytes.
"""
import sys,subprocess,json,hashlib
from candidates import generate
def run(exe):
 failed=0
 for doc,result,pair in generate():
  raw=(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n').encode()
  for observer in ('ordinary','linked-exact'):
   try:
    p=subprocess.run([exe,doc['batch']+'/'+doc['start'],observer,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=30)
    if p.returncode or not p.stdout.endswith(b'\n'):raise ValueError('noncomplete exit '+str(p.returncode))
    rows=[json.loads(l) for l in p.stdout.decode().split('\n')[:-1]]
    end=rows[-1];assert end['kind']=='public-projection'
    projected=end['projection'];assert projected['result']==result
    last=next(r for r in reversed(rows) if r.get('kind')=='private-event')
    assert last['settled']==[1000-pair[0],1000-pair[1]]
    if observer=='linked-exact':assert projected['selected_debit']==[1,0] and projected['available']==[999,1000]
    print(doc['start'],observer,'MATCH',hashlib.sha256(p.stdout).hexdigest())
   except (ValueError,AssertionError,KeyError,StopIteration,subprocess.TimeoutExpired) as e:
    failed+=1;print(doc['start'],observer,'NOT MATCHED',type(e).__name__)
 return failed
if __name__=='__main__':sys.exit(bool(run(sys.argv[1])))
