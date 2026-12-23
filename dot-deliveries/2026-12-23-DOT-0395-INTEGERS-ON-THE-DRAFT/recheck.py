from native_corrected import *
rows=load('NATIVE-SCHEDULE.json')
for r in rows:
 if r['op'] not in ('size','check'):continue
 for ed,d,pr in [(3,old,r['old']),(4,new,r['new'])]:
  print(json.dumps(run(wrap(d,r['op']),deserialize(r['args']),'n'+str(r['id'])+'-'+r['op'],ed,pr),ensure_ascii=False),flush=True)
for key,a,v,d in checker_samples():
 if key!='matrix':continue
 print(json.dumps(run(d,v,key,4,result(d,v)),ensure_ascii=False),flush=True)
d=load('MATRIX-SIGNED.json')
def mat(a):return ((z(a),),)
a=(1,1,mat(-2),mat(2),mat(-1),mat(-1),mat(1),mat(1),mat(2),());bad=list(a);bad[8]=mat(3)
for key,v in [('matrix-negative',a),('matrix-false',tuple(bad))]:
 print(json.dumps(run(d,v,key,4,result(d,v)),ensure_ascii=False),flush=True)
