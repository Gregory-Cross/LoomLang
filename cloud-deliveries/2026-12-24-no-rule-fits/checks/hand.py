"""hand.py : what OWED.md says of S3 B06's own example, against the compiled program. Written from OWED.md."""
import os,sys,json,types,subprocess
sys.path[:0]=[os.environ['LOOM_SHIM'],os.environ['LOOM_TREE']+'/compiler/m2/development']
import both
m=types.ModuleType('launcher'); m.LIMIT=8000000; sys.modules['launcher']=m; subprocess.CREATE_NO_WINDOW=0
import a1_unmatched as U
ok=lambda n,x: print('ok ' if x else 'NOT',n)
d=U.STARTS['twice']; c=both.compiled(both.image(d,'production'),d,'linked-exact'); r=[json.loads(x) for x in c[1].splitlines()]
ok('exit 0, nothing on stderr',c[0]==0 and not c[2]); ok('9 lines',len(r)==9); ok('order',[x.get('event') or x.get('transition') or x['kind'] for x in r]==['entry','local','case','let-extension','local','local','call','rule-selection','public-projection'])
s=r[7]; ok('available 0,0 after the call and the search still runs',s['available']==[0,0]); ok('no selected, one rejected rule 0 at place 1',"selected" not in s and [(x['rule'],x['failing_position'],x['failure']) for x in s['rejected']]==[(0,1,dict(expected=['b',1,0],observed=['a',2,0],payload_depth=0,reason='different-tag'))])
ok('failure',s['failure']==dict(definition='f',argument_references=[['formed',1]]*2,held=[])); ok('words',(s['selection'],s['phase'],s['activation'],s['callee_activation'],s['call_commit_ordinal'],s['target'])==('unmatched','RuleSelection',1,2,6,'f'))
p=r[8]; ok('projection',p['projection']==dict(available=[0,0],failure=dict(held=[],payload=dict(arguments=['a.0(7)']*2,definition='f')),later_readable_state={},public_actions=[],selected_debit=[1,0]))
ok('6 accesses, marked 1 1 1 2 2 2',[x['failure_argument'] for x in p['private_projection_accesses']]==[1,1,1,2,2,2]); l=c[3]
ok('live record',l['status']=='done' and l['owners_acquired']==l['owners_released'] and l['backstop_releases']==l['held_before_close']==0 and l['records_published']==9 and l['stdout_transport']=='ok'); print('status is',l['status'])
