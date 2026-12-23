from native import *
d=load('MATRIX-SIGNED.json')
def mat(a):return ((z(a),),)
a=(1,1,mat(-2),mat(2),mat(-1),mat(-1),mat(1),mat(1),mat(2),())
bad=list(a);bad[8]=mat(3);bad=tuple(bad)
cases=[('matrix-negative',a,'1'),('matrix-false',bad,'0')]
if sys.argv[1]=='freeze':
 pathlib.Path('MATRIX-EXTRA-FREEZE.json').write_text(json.dumps([dict(key=k,args=serialize(x),expected=y)for k,x,y in cases],indent=2)+'\n')
else:
 for k,x,y in cases:
  p=result(d,x);print(json.dumps(dict(key=k,model=p,expected=y),ensure_ascii=False),flush=True)
  if p['status']=='return' and p['answer']==y:print(json.dumps(run(d,x,k,4,p),ensure_ascii=False),flush=True)
