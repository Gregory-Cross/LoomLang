"""Frozen finite boundary supplement; source controls independent of model admission."""
import json,hashlib,time,resource,pathlib,sys
from panel import doc,serialize,sha,M,B,archive
D=pathlib.Path(__file__).resolve().parent
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def inputframe(n,tail):
 # Exact framing length witness (same valid JSON value padded with spaces).
 b=b'{}'+b' '*(n-3)+tail
 # On the last allowed byte, non-LF is incomplete. Only test framing, not admission.
 return dict(length=len(b),sha256=sha(b),policy='FRAMED' if len(b)<=8000000 and b.endswith(b'\n') else 'INCOMPLETE')
def depth(k):
 b=b'['*k+b'0'+b']'*k
 try:B.parse(b);ok=True
 except ValueError:ok=False
 return dict(open_containers=k,reader_model_pass=ok,source_expected=k<=64)
def root_start(k):
 d=doc(f'boundary-root-{k}');d['pool']['n']=1;d['pool']['v']=['tuple',['n']*k];d['program']['definitions']['d'].update(root='r',sites={'r':['local','d.p']})
 return d
def main():
 rows=[dict(kind='framing',**inputframe(8000000,b'\n')),dict(kind='framing',**inputframe(8000000,b' ')),dict(kind='depth',**depth(64)),dict(kind='depth',**depth(65))]
 for k in (99999,100000):
  d=root_start(k);raw=serialize(d)
  r=dict(kind='offered-walk',slots=k,offered_visits=k+1,input_bytes=len(raw),input_sha256=sha(raw),source_admitted=(k+1<=100000),projection_expected_accesses=k+2)
  if r['source_admitted']:
   rc,new=M.evaluate(raw,'ordinary')
   r.update(model_rc=rc,model_run_status='RETURN' if rc==0 else 'REFUSED')
   if rc==0:
    line=new[-1];n=M.wire(new);r.update(new_sha256=sha(n),new_bytes=len(n),actual_projection_accesses=len(line['private_projection_accesses']),legacy_status='CAP_NOT_RUN')
    assert len(line['private_projection_accesses'])==k+2
  else:r['model_run_status']='NOT_RUN_SOURCE_REFUSES';r['expected_exit']=2
  rows.append(r)
 (D/'BOUNDARY.json').write_text(json.dumps(rows,indent=2)+'\n')
 print(rows,flush=True)
if __name__=='__main__':main()
