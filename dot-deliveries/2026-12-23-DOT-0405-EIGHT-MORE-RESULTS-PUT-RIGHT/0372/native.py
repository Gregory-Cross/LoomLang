"""Exact bound 0359 capture helper, new serial plan and actual-game disposition comparator."""
from checker import *
import fcntl,time,importlib.util
from pathlib import Path
SRC='dot-deliveries/2026-12-23-DOT-0359-CAN-A-GRAPH-BE-DRAWN-FLAT/native.py';p=P.parent/'inputs'/SRC;r=next(r for r in json.loads((P/'INPUT_BINDINGS.json').read_text())['files'] if r['path']==SRC);assert sha(p.read_bytes())==r['sha256']
spec=importlib.util.spec_from_file_location('graph_native_0359',p);cap=importlib.util.module_from_spec(spec);spec.loader.exec_module(cap);cap.Path=Path
def main():
 exe=Path(sys.argv[1]).resolve();lock=Path(sys.argv[2]).resolve();pred=Path(sys.argv[3]);out=Path(sys.argv[4]);rawdir=Path(sys.argv[5]);assert sha(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 X=[r for r in map(json.loads,pred.read_text().splitlines()) if r['status']=='MODEL_RETURN'];X.sort(key=lambda r:(0 if r['cohort'] in ('game','control','full-game') else 1,r['W'],r['key']));rawdir.mkdir(exist_ok=True);i=0;active=0;groups=0
 with out.open('x',buffering=1) as f:
  while i<len(X):
   with lock.open('ab') as l:
    fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic();batch=0
    while i<len(X) and batch<100 and (not batch or time.monotonic()-t<4.4):
     r=X[i];x=unpack(r['input']);assert sha(compact(pack(x)).encode())==r['root_sha256'];d=document(x,r['key'],{'W':r['W'],'C':r['C']});raw=encode(d);assert sha(raw)==r['sha256'] and len(raw)==r['bytes'];a=cap.capture(exe,raw,d,rawdir if r['key'] in ('dead-end','cycle-draw','Nim-123','tic-tac-toe-late','false-00-2') else None)
     good=a['exit']==0 and a['incomplete'] is None and not a['stderr_bytes'] and a['record_consistent'] and a['paid']==[r['W'],r['C']] and a['commits']==r['E'] and a['projection'] is not None and a['projection']['result']==cap.normalize(r['out'])
     a.update(key=r['key'],cohort=r['cohort'],expected=r['expected'],status='MATCH' if good else 'CAP' if a['incomplete'] in ('stream-cap','timeout','fatal-abort') or a['incomplete'] and a['incomplete'].startswith('signal:') else 'DIFF',input_sha256=r['sha256']);f.write(compact(a)+'\n');i+=1;batch+=1
     if a['status']!='MATCH':print(r['key'],a['status'],a['incomplete'],a['stderr_head'],flush=True)
     if a['status']=='DIFF':return 1
    active+=time.monotonic()-t;groups+=1
   time.sleep(.025);print('progress',i,'/',len(X),'groups',groups,'active',round(active,6),flush=True)
 print('complete',len(X),'groups',groups,'active',round(active,6),flush=True);return 0
if __name__=='__main__':raise SystemExit(main())
