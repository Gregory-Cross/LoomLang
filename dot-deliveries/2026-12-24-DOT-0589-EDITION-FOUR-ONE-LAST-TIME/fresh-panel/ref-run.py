#!/usr/bin/env python3
"""Fresh reference capture: raw records never persisted. One worker, bounded."""
import argparse,collections,hashlib,json,os,selectors,signal,subprocess,time
from pathlib import Path
from fresh import named,enc,OBS
ROOT=Path(__file__).resolve().parent
MAX=8*1024*1024
TIME=20
PREFIX=(b'refused:',b'program:',b'document:',b'reader:')
def cover(line,counts):
    try:r=json.loads(line)
    except Exception:return
    kind=r.get('kind')
    if kind is not None:counts['kind:'+str(kind)]+=1
    if kind=='private-event':
        counts['event:'+str(r.get('event'))]+=1
        prim=r.get('primitive',{})
        if isinstance(prim,dict) and 'route' in prim:counts['route:'+str(prim['route'])]+=1
        for f in r.get('fragments',[]):
            if 'phase' in f:counts['phase:'+str(f['phase'])]+=1
    return kind
def run(exe,b,obs,key,counts):
    p=subprocess.Popen([str(exe),key,obs,'program-stdin',str(len(b))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    # bounded input well under OS pipe capacity; blocking write completes as evaluator reads input first
    try:p.stdin.write(b);p.stdin.close()
    except BrokenPipeError:pass
    sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ,'o');sel.register(p.stderr,selectors.EVENT_READ,'e')
    h=hashlib.sha256();n=lines=0;err=bytearray();buf=b'';last_kind=None;stop=None;deadline=time.monotonic()+TIME
    try:
        while sel.get_map():
            delay=deadline-time.monotonic()
            if delay<=0:stop='timeout';break
            events=sel.select(delay)
            if not events:stop='timeout';break
            for key,_ in events:
                chunk=os.read(key.fd,65536)
                if not chunk:sel.unregister(key.fileobj);continue
                if key.data=='e':
                    if len(err)+len(chunk)>MAX:stop='stderr-cap';break
                    err.extend(chunk);continue
                if n+len(chunk)>MAX:stop='stdout-cap';break
                h.update(chunk);n+=len(chunk);buf+=chunk
                parts=buf.split(b'\n');buf=parts.pop()
                for line in parts:
                    lines+=1;last_kind=cover(line,counts)
            if stop:break
        if stop:p.kill()
        rc=p.wait(timeout=3)
    finally:
        sel.close()
        for v in (p.stdout,p.stderr):v.close()
        if p.poll() is None:p.kill();p.wait()
    first=next((x.decode() for line in bytes(err).split(b'\n') for x in PREFIX if line.startswith(x)),None)
    if stop:status=stop
    elif rc==0 and n and not buf and last_kind in ('projection','pre-entry','public-projection'):status='complete'
    elif rc==2 and first is not None and n==0:status='refused'
    elif rc==0:status='exit0-without-complete'
    else:status='incomplete'
    return {'exit':rc,'status':status,'bytes':n,'lines':lines,'sha256':h.hexdigest(),'refusal':first}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('first',type=int);ap.add_argument('last',type=int);a=ap.parse_args()
    out=ROOT/f'ref-{a.first:05d}-{a.last:05d}.jsonl'
    counts=collections.Counter();status=collections.Counter();t=time.monotonic()
    with out.open('w') as f:
        for i,k,d in named():
            if i<a.first:continue
            if i>=a.last:break
            blob=enc(d)
            for obs in OBS:
                z=run(ROOT/'ref-build/evaluator',blob,obs,d['batch']+'/'+d['start'],counts)
                z.update(i=i,kind=k,observer=obs,start_sha256=hashlib.sha256(blob).hexdigest())
                f.write(json.dumps(z,separators=(',',':'))+'\n');f.flush();status[(k,z['status'])]+=1
    (ROOT/f'ref-{a.first:05d}-{a.last:05d}.coverage.json').write_text(json.dumps({'coverage':counts,'status':{k+'|'+s:n for (k,s),n in status.items()},'seconds':time.monotonic()-t},sort_keys=True,indent=2)+'\n')
    print('range',a.first,a.last,'offers',sum(status.values()),'seconds',time.monotonic()-t)
if __name__=='__main__':main()
