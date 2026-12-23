import copy,json,baseline as B,candidate as M
from pathlib import Path
D=Path(__file__).resolve().parent
u=B.number('u',1);b=B.case(['formed',1],'option',2,1,u);r=B.tup(['formed',2],[u,b,u,b])
t,rr,reads=M.project([r],'ordinary',False)
assert t==['A1',[['option','1']],[['n','1'],['c',0,0],['t',[0,1,0,1]]],[2]]
assert rr==[['formed',2]]
expected=[
 ('construction-header',r.r,None,None),('construction-slot',r.r,1,u.r),('natural-payload',u.r,None,None),
 ('construction-slot',r.r,2,b.r),('construction-header',b.r,None,None),('construction-slot',b.r,1,u.r),
 ('construction-slot',r.r,3,u.r),('construction-slot',r.r,4,b.r)]
assert reads==[M.access('ordinary',ref,None,k,**({'position':p,'obtained_reference':child} if p else {}))for k,ref,p,child in expected]
line=dict(kind='public-projection',batch='B',start='s',observer='ordinary',projection=dict(public_actions=[],later_readable_state={},result=t),private_projection_roots=rr,private_projection_accesses=reads)
old=M.to_legacy(line);assert len(old['private_projection_accesses'])==13
t1,rr1,a1=M.project([r,b,r],'ordinary',True);assert t1[3]==[2,1,2] and all(x['failure_argument']==1 for x in a1)
t2,rr2,a2=M.project([u,b,r],'ordinary',True);assert t2[3]==[0,1,2] and [x['failure_argument']for x in a2]==[1,2,2,3,3,3,3,3]
fail=dict(line,projection=dict(public_actions=[],later_readable_state={},failure=dict(held=[],payload=dict(definition='f',arguments=t1))),private_projection_roots=rr1,private_projection_accesses=a1)
assert len(M.to_legacy(fail)['projection']['failure']['payload']['arguments'])==3
same=B.number('u2',1);b2=B.case(['formed',3],'option',2,1,same);r2=B.tup(['formed',4],[u,b,same,b2])
t3,_,a3=M.project([r2],'ordinary',False);assert t3==t and len(a3)==11
mutants=[]
def check(name,fn):
 z=copy.deepcopy(line);fn(z)
 try:M.terminal_graph(z);mutants.append((name,'NOT_REFUSED'));raise AssertionError(name)
 except (ValueError,KeyError,IndexError):mutants.append((name,'REFUSED'))
check('missing slot',lambda x:x['private_projection_accesses'].pop(7))
check('duplicate header',lambda x:x['private_projection_accesses'].append(x['private_projection_accesses'][0]))
check('swapped root',lambda x:x.update(private_projection_roots=[u.r]))
check('wrong obtained reference',lambda x:x['private_projection_accesses'][1].update(obtained_reference=b.r))
check('wrong phase',lambda x:x['private_projection_accesses'][0].update(phase='Stage'))
check('wrong observer',lambda x:x['private_projection_accesses'][1].update(observer='linked-exact'))
check('extra root',lambda x:x['private_projection_roots'].append(u.r))
check('extra field',lambda x:x['private_projection_accesses'][1].update(failure_argument=1))
check('unused tag',lambda x:x['projection']['result'][1].append(['a','0']))
check('child order changes row numbering',lambda x:x['projection']['result'][2][2][1].reverse())
(D/'BLIND-EXAMPLE.jsonl').write_bytes(M.wire([line]))
(D/'BLIND-OLD.jsonl').write_bytes(M.wire([old]))
(D/'BLIND-FAILURE.jsonl').write_bytes(M.wire([fail]))
(D/'REVIEW-RESULT.json').write_text(json.dumps(dict(controls=mutants,body_accesses_shared=len(reads),body_accesses_distinct_equal=len(a3),old_accesses=len(old['private_projection_accesses'])),indent=2)+'\n')
print(mutants)
