import sys,copy,json,hashlib,resource
from pathlib import Path
root=Path(__file__).resolve().parent; sys.path.insert(0,str(root.parent/'delivery'));import proposer,checker_a,checker_b
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
raw=(root/'START.json').read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest();out=[]
for label,propose,checker in [('A',proposer.build_a,checker_a.verify),('B',proposer.build_b,checker_b.verify)]:
 c=propose(raw);c=json.loads(json.dumps(c));assert c['definition']=='main' and any(x['definition']=='helper' for x in c['table']);base=(json.dumps(c,sort_keys=True,indent=2)+'\n').encode();(root/(label+'-BASE.json')).write_bytes(base);r=checker(raw,c);out.append(dict(kernel=label,change='base',status=r[0],reason=r[1],certificate_sha=sha(base),bounds=c['bounds']));
 for kind in ('underestimate','wrong-observer','remove-recurrence'):
  q=copy.deepcopy(c)
  if kind=='underestimate':q['bounds']['prefix'][0][0]=min(q['bounds']['prefix'][0][0],52);q['bounds']['prefix'][1][0]=52
  elif kind=='wrong-observer':q['observer']='linked-exact'
  else:q['table']=[row for row in q['table'] if row['definition']!='helper']
  b=(json.dumps(q,sort_keys=True,indent=2)+'\n').encode();(root/(label+'-'+kind+'.json')).write_bytes(b);r=checker(raw,q);out.append(dict(kernel=label,change=kind,status=r[0],reason=r[1],certificate_sha=sha(b),bounds=q['bounds']))
(root/'RESULTS.json').write_text(json.dumps(out,indent=2)+'\n')
for x in out:print(x['kernel'],x['change'],x['status'],x['reason'],x['bounds'])
assert all(x['status']==('CONDITIONAL' if x['change']=='base' else 'REFUSED') for x in out)
