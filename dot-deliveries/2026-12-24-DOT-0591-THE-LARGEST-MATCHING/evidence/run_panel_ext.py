#!/usr/bin/env python3
"""Author native E4 ordinary panel. Streams records without keeping them; bounded by time and bytes."""
from pathlib import Path
import json,sys,hashlib,time,subprocess,os,select
q=Path(__file__).resolve().parent
sys.path.insert(0,str(q/'delivery/shelf'))
from finder import find
from start import start
base=json.loads((q/'delivery/shelf/input-1.json').read_text())
def cases():
 yield 'sample1',base,1
 yield 'sample2',json.loads((q/'delivery/shelf/input-2.json').read_text()),1
 yield 'out-of-range',{**base,'edges':base['edges']+[[2,0]]},0
 yield 'bad-pair',{**base,'edges':base['edges']+[[0,0,0]]},0
 yield 'nonedge',{**base,'matching':[[0,0],[1,1]]},0
 yield 'repeat-left',{**base,'matching':[[0,0],[0,1]]},0
 yield 'repeat-right',{**base,'matching':[[0,0],[1,0]]},0
 yield 'uncovered',{**base,'left_cover':[1],'right_cover':[1]},0
 yield 'bad-size',{**base,'matching':[]},0
 yield 'bad-cover-place',{**base,'left_cover':[0,2]},0
 yield 'bad-array',{**base,'left_cover':0},0
 yield 'duplicate-cover-padding',{**base,'left_cover':[0,0,1]},0
 yield 'duplicate-graph',{**base,'edges':base['edges']+[[0,0]]},1
 yield 'zero-side',find({'left':0,'right':3,'edges':[]}),1
 for n in range(9):
    yield 'dense-'+str(n),find({'left':n,'right':n,'edges':[[i,j] for i in range(n) for j in range(n)]}),1
def run(name,case,want):
 d=start(case,name=name)
 data=json.dumps(d,separators=(',',':')).encode()
 t=time.monotonic()
 p=subprocess.Popen([str(q/'e4-build/evaluator'),'matching/'+name,'ordinary','program-stdin',str(len(data))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
 p.stdin.write(data);p.stdin.close()
 h=hashlib.sha256();b=0;lines=0;buf=b'';last=None;paid=None;limit=None
 while True:
    if time.monotonic()-t>60:limit='TIME_CAP';break
    if not select.select([p.stdout],[],[],max(0,60-(time.monotonic()-t)))[0]:limit='TIME_CAP';break
    z=os.read(p.stdout.fileno(),65536)
    if not z:break
    h.update(z);b+=len(z)
    if b>512_000_000:limit='STREAM_CAP';break
    buf+=z
    while (i:=buf.find(b'\n'))>=0:
       line,buf=buf[:i],buf[i+1:];lines+=1
       row=json.loads(line)
       if 'committed_pair' in row:paid=row['committed_pair']
       if 'projection' in row:last=row['projection']
 if limit:p.kill()
 rc=p.wait(timeout=10)
 end=(last or {}).get('result')
 status=limit or ('MATCH' if str(end)==str(want) and rc==0 else ('INCOMPLETE' if rc==0 and end is None else 'DIFF'))
 return {'case':name,'expected':want,'status':status,'exit':rc,'result':end,'projection':last if end is None else None,'paid':paid,'lines':lines,'bytes':b,'sha256':h.hexdigest(),'start_sha256':hashlib.sha256(data).hexdigest(),'seconds':round(time.monotonic()-t,4)}
if __name__=='__main__':
 if sys.argv[1]=='freeze':
    print(json.dumps([{'case':n,'input':d,'expected':w} for n,d,w in cases()],indent=2));raise SystemExit
 for name,d,w in cases():
    if name==sys.argv[1]:print(json.dumps(run(name,d,w)),flush=True);break
 else:raise SystemExit('unknown case')
