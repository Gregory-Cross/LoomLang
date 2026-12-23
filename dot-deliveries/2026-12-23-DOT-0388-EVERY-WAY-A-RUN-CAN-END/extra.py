from panel import *
from native import *
def cases():
 for key,w in [('twelve-short',40),('twelve-fit',44)]:
  d=fresh(key);d['pool']['twelve']=12;d['admissions']['input']='twelve';d['grant']={'W':w,'C':5}
  yield key,d,'stop' if w==40 else 'return',[3,0] if w==40 else [44,4],None if w==40 else 14
 d=load(P/'corrected/docs/start/no-solution.json');d['pool']['multipliers'][1][-1]='+2';yield 'bad-multiplier',d,'return',None,'truth.0(⟨⟩)'
with open(P/'EXTRA.jsonl','w') as f:
 for key,d,k,paid,expected in cases():
  b=canon(d);path=P/'starts'/(key+'.json');path.write_bytes(b)
  for ob in ('ordinary','linked-exact'):
   with open(lock,'a') as l:
    fcntl.flock(l,fcntl.LOCK_EX)
    with open(Q/'extra.out','w+b') as o,open(Q/'extra.err','w+b') as e:
     t=time.monotonic()
     try:st=subprocess.run([str(exe),d['batch']+'/'+d['start'],ob,'program-stdin',str(len(b))],input=b,stdout=o,stderr=e,preexec_fn=cap,timeout=12).returncode
     except subprocess.TimeoutExpired:st='TIMEOUT'
     sec=time.monotonic()-t;o.seek(0);e.seek(0);raw=o.read();err=e.read()
    fcntl.flock(l,fcntl.LOCK_UN)
   rs=list(map(json.loads,raw.splitlines()));p=rs[-1].get('projection',{});last=[x for x in rs if x.get('kind')=='private-event'][-1]
   exact=st==0 and not err and (p.get('result')==expected if k=='return' else p.get('stop')=={'axis':'work'}) and (paid==None or last['committed_pair']==paid)
   row=dict(key=key,observer=ob,status=st,projection=p,paid=last['committed_pair'],request=last.get('requested'),deficits=last.get('deficits'),exact=exact,seconds=sec,record=archive('extra-'+key+'-'+ob,'out',raw),stderr=err.decode(errors='replace'))
   print(json.dumps(row,ensure_ascii=False,separators=(',',':')),file=f)
