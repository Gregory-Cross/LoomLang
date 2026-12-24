"""Synthetic own-child cap control only, no native Loom program mutation."""
import runner,subprocess,sys,time,json
runner.SECONDS=.2
def child(exe,raw,observer,native):
 p=subprocess.Popen([sys.executable,'-c','import os,time; os.close(1); os.close(2); time.sleep(2)'],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=runner.limit)
 return p
runner.launch=child
with runner.slot():
 t=time.monotonic();r=runner.run_pair(None,b'{}','ordinary')
 e=time.monotonic()-t
 print(json.dumps(dict(elapsed=e,reference_reason=r['reference']['reason'],compiled_reason=r['compiled']['reason'],reference_exit=r['reference']['exit'],compiled_exit=r['compiled']['exit'],both_timeout=r['reference']['reason']==r['compiled']['reason']=='timeout')))
 assert e<2 and r['reference']['reason']==r['compiled']['reason']=='timeout'
