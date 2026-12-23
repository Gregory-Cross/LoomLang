import sys,json,pathlib,copy,resource,hashlib
p=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(p/'price'))
import guard_io,checker_a,checker_b,proposer,kernel_b,reader_bridge
from mutants import start
from new_panel import raw
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
for i,line in enumerate((p/'rerun/panel.jsonl').open()):
 r=json.loads(line)
 ans=reader_bridge.check(raw(r['document']));print(json.dumps({'i':i,**ans}),file=sys.stdout)
d=start('local.read',8);r=raw(d)
with (p/'rerun/guards.jsonl').open('w') as f:
 def emit(o):print(json.dumps(o),file=f)
 for arm,make,checker in [('A',proposer.build_a,checker_a),('B',proposer.build_b,checker_b)]:
  c=make(r)
  for kind in ('profile','grant','descriptor','observer','digest'):
   z=copy.deepcopy(d);q=copy.deepcopy(c)
   if kind=='profile':z['context']['descriptors']['profile']='a3a-pair'
   elif kind=='grant':z['grant'].pop('C')
   elif kind=='descriptor':z['context']['descriptors']['hash']='0'*64
   elif kind=='observer':q['observer']='linked-exact'
   rr=raw(z);q['document_sha256']=guard_io.sha(rr) if kind!='digest' else '0'*64
   v=checker.verify(rr,q);assert v[0]=='REFUSED';emit(dict(arm=arm,kind=kind,status=v))
 c=proposer.build_b(r);z=c['table'][-1];D,S,F=z['summary'];z['summary']=([['n',0,1]],S,F);c['bounds']['result_width']=[1,1]
 clean=checker_b.verify(r,c);old=kernel_b.within
 def weakened(s,t):return old((t[0],s[1],s[2]),t)
 kernel_b.within=weakened
 try:bad=checker_b.verify(r,c)
 finally:kernel_b.within=old
 emit(dict(kind='B-result-equality',clean=clean,weakened=bad,actual_width=4,claimed_width=[1,1]));assert clean[0]=='REFUSED' and bad[0]=='CONDITIONAL'
