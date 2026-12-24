import json,copy,runpy,hashlib,sys
from pathlib import Path
q=Path(sys.argv[1]);out=Path(sys.argv[2]);src=q/'inputs/dot-deliveries/2026-12-24-DOT-0626-A-COLOURING-THAT-CANNOT-BE-BETTER'
p=json.loads((src/'packed.json').read_bytes());model=runpy.run_path(str(src/'model.py'))['metered']
c4=[4,2,[10,5,10,5],[0,1,0,1],[0,1]]
c5=[5,3,[18,5,10,20,9],[0,1,0,1,2],[0,1,2]]
rows=[]
for name,data,code,grant,stop in [('reader-C4',c4,1,[10**9,10**9],None),('reader-C5',c5,5,[10**9,10**9],None),('reader-C4-zero',c4,1,[0,0],'work')]:
 got,price,events=model(p,data);assert got==code
 a=copy.deepcopy(p);pool=a['pool'];memo={('n',v):s for s,v in pool.items()}
 def intern(x):
  if type(x)is int:key=('n',x);val=x
  else:
   ss=tuple(intern(v) for v in x);key=('t',ss);val=['tuple',list(ss)]
  if key not in memo:
   s='i'+str(len(pool));assert s not in pool;pool[s]=val;memo[key]=s
  return memo[key]
 label=intern(data);e=a['program']['entry']
 doc=dict(batch='colour631-reader',start=name,context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'h':label},offered=['h'],builtin_pool=a['builtin_pool'],grant=dict(zip(('W','C'),grant)),declarations=a['declarations'],program=a['program'],selection=[e,'entry',1])
 b=json.dumps(doc,separators=(',',':')).encode();(out/'starts'/(name+'.json')).write_bytes(b)
 rows.append(dict(name=name,data=data,expected=code,price=price,events=events,grant=grant,expected_stop=stop,group='reader',observers=['ordinary'],start_sha=hashlib.sha256(b).hexdigest(),prior=None))
(out/'PLAN.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
