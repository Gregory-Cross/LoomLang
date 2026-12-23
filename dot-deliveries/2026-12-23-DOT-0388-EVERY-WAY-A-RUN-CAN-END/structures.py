from panel import *
from native import *
def cases():
 d=fresh('structural-zero');setroot(d,{'s':['case_of','a','option',[[0,'b']],'e'],'a':['local','main.x'],'b':['literal','two'],'e':['literal','two']},'s');d['grant']={'W':2,'C':0};d['selection']=['main','a',1]
 yield d,'return',[2,0],'option.0(⟨⟩)',([1,0],[0,0]),0
 for host in (False,True):
  key='pending-analysis-host' if host else 'pending-analysis-work';d=fresh(key);rul(d,[['var','v']],body='read');m=d['program']['definitions']['main'];m['root']='s';m['sites'].update(s=['case_of','call','option',[[0,'b']],'e'],b=['literal','two'],e=['literal','two']);d['selection']=['f','body',1];d['grant']={'W':10 if host else 3,'C':0}
  if host:d['context']['schedule']={'selection':['f','body',1],'after':'commit','cause':'test-cut'}
  yield d,'host' if host else 'stop',[4 if host else 3,0],None,([1,0],[6,0]) if host else ([0,0],[0,0]),1
with open(P/'STRUCTURAL.jsonl','w') as f:
 for d,k,paid,value,sample,cuts in cases():
  b=canon(d);key=d['start'];(P/'starts'/(key+'.json')).write_bytes(b)
  for ob in ('ordinary','linked-exact'):
   with open(lock,'a') as l:
    fcntl.flock(l,fcntl.LOCK_EX)
    with open(Q/'extra.out','w+b') as o,open(Q/'extra.err','w+b') as e:
     t=time.monotonic()
     try:st=subprocess.run([str(exe),d['batch']+'/'+key,ob,'program-stdin',str(len(b))],input=b,stdout=o,stderr=e,preexec_fn=cap,timeout=12).returncode
     except subprocess.TimeoutExpired:st='TIMEOUT'
     sec=time.monotonic()-t;o.seek(0);e.seek(0);raw=o.read();err=e.read()
    fcntl.flock(l,fcntl.LOCK_UN)
   rs=list(map(json.loads,raw.splitlines()));p=rs[-1].get('projection',{});last=[x for x in rs if x.get('kind')=='private-event'][-1];actual_cuts=sum(x.get('transition')=='analysis-subject-cut' for x in rs)
   expected=p.get('result')==value if k=='return' else p.get('stop')==({'cause':'test-cut'} if k=='host' else {'axis':'work'})
   exact=st==0 and not err and expected and last['committed_pair']==paid and actual_cuts==cuts and (ob=='ordinary' or [p['selected_debit'],p['available']]==list(sample))
   print(json.dumps(dict(key=key,observer=ob,status=st,projection=p,paid=last['committed_pair'],cuts=actual_cuts,exact=exact,seconds=sec,record=archive('structural-'+key+'-'+ob,'out',raw)),ensure_ascii=False),file=f)
