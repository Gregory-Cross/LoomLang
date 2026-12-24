"""Construct a frozen public mathematical corpus, preserving all prior offer IDs."""
from pathlib import Path
import hashlib,json,itertools,copy,sys,runpy
q=Path(sys.argv[1]);out=Path(sys.argv[2])
src=q/'inputs/dot-deliveries/2026-12-24-DOT-0626-A-COLOURING-THAT-CANNOT-BE-BETTER'
model=runpy.run_path(str(src/'model.py'))['metered']
prog=json.loads((src/'packed.json').read_bytes())
H=lambda b:hashlib.sha256(b).hexdigest()
plans=[]
def doc(data,name,grant):
 p=copy.deepcopy(prog);pool=p['pool'];memo={('n',v):s for s,v in pool.items()}
 def intern(x):
  if type(x) is int:key=('n',x);val=x
  elif isinstance(x,list):
   ss=tuple(intern(v) for v in x);key=('t',ss);val=['tuple',list(ss)]
  else:raise ValueError(x)
  if key not in memo:
   s='i'+str(len(pool));assert s not in pool;pool[s]=val;memo[key]=s
  return memo[key]
 label=intern(data);e=p['program']['entry'];site=p['program']['definitions'][e]['root']
 return dict(batch='colour631',start=name,context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'h':label},offered=['h'],builtin_pool=p['builtin_pool'],grant=dict(zip(('W','C'),grant)),declarations=p['declarations'],program=p['program'],selection=[e,site,1])
def add(name,data,expected,group,observers=('ordinary',),exact=False,stop=None,prior=None):
 got,price,events=model(prog,data);assert got==expected,(name,got,expected)
 grant=price.copy() if exact or stop else [10**9,10**9]
 if stop: grant[0 if stop=='work' else 1]-=1
 assert min(grant)>=0
 b=json.dumps(doc(data,name,grant),separators=(',',':')).encode()
 (out/'starts'/(name+'.json')).write_bytes(b)
 plans.append(dict(name=name,data=data,expected=expected,price=price,events=events,grant=grant,expected_stop=stop,group=group,observers=list(observers),start_sha=H(b),prior=prior))
for panel in ['PANEL','SUPPLEMENT','READER-PANEL']:
 rows=json.loads((src/(panel+'.json')).read_text())['records']
 pmap={r['name']:r for r in rows if r['format']=='packed'}
 for r in rows:
  p=pmap[r['name']]; assert p['expected']==r['expected']
  if r['format']=='plain' and len(r['data'])==5 and r['name']!='row-range':
   n,k,G,C,Q=r['data'];t=[n,k,[sum(v<<j for j,v in enumerate(a)) for a in G],C,Q]
   assert t==p['data'],(r['name'],t,p['data'])
  prior=dict(panel=panel,format=r['format'],name=r['name'],prior_price=r['price'],translation=('identity' if r['format']=='packed' else ('matched malformed width analogue' if r['name']=='row-range' else 'shape-preserving row conversion' if len(r['data'])==5 else 'unchanged malformed outer shape')))
  add(panel.lower()+'-'+r['format']+'-'+r['name'],p['data'],r['expected'],'prior44',prior=prior)
def graph(n,k,edges,c,q):
 G=[0]*n
 for i,j in edges:
  assert 0<=i<j<n
  G[i]|=1<<j;G[j]|=1<<i
 return [n,k,G,c,q]
K4=graph(4,4,itertools.combinations(range(4),2),list(range(4)),list(range(4)))
P5=graph(5,2,[(i,i+1) for i in range(4)],[0,1,0,1,0],[0,1])
K33=graph(6,2,[(i,j) for i in range(3) for j in range(3,6)],[0,0,0,1,1,1],[0,3])
E=sorted(set(tuple(sorted((i,(i+1)%5))) for i in range(5))|set(tuple(sorted((i+5,(i+2)%5+5))) for i in range(5))|{(i,i+5) for i in range(5)})
assert len(E)==15 and all(sum(i in e for e in E)==3 for i in range(10))
c=next(list(c) for c in itertools.product(range(3),repeat=10) if all(c[i]!=c[j] for i,j in E))
tri=[q for q in itertools.combinations(range(10),3) if all(e in E for e in itertools.combinations(q,2))]
assert not tri
pet=graph(10,3,E,c,[0,1,2])
for name,x,code in [('K4',K4,1),('P5',P5,1),('K33',K33,1),('Petersen',pet,5)]:
 add('known-'+name,x,code,'known',('ordinary','linked-exact'))
# Separate semantic controls: only small data changes, each targeted known phase.
def changed(name,change,expected,base=K4):
 x=copy.deepcopy(base);change(x);add('fault-'+name,x,expected,'planted')
changed('k-too-large',lambda x:x.__setitem__(1,5),2)
changed('n-not-natural',lambda x:x.__setitem__(0,[]),2)
changed('row-not-natural',lambda x:x[2].__setitem__(0,[]),2)
changed('colour-row-short',lambda x:x[3].pop(),2)
changed('diagonal',lambda x:x[2].__setitem__(0,x[2][0]|1),3)
changed('asymmetry',lambda x:x[2].__setitem__(0,x[2][0]^2),3)
changed('high-bit',lambda x:x[2].__setitem__(0,x[2][0]|16),3)
changed('colour-range',lambda x:x[3].__setitem__(0,4),4)
changed('colour-edge',lambda x:x[3].__setitem__(0,1),4)
changed('clique-duplicate',lambda x:x[4].__setitem__(1,0),5)
changed('clique-descending',lambda x:x.__setitem__(4,[1,0,2,3]),5)
changed('clique-nonedge',lambda x:x[4].__setitem__(1,2),5, P5)
changed('clique-range',lambda x:x[4].__setitem__(3,4),5)
def two(x):x[2][0]|=1;x[3][0]=4
changed('priority-graph-colour',two,3)
def two2(x):x[3][0]=4;x[4][1]=0
changed('priority-colour-clique',two2,4)
wrong=copy.deepcopy(P5);wrong[4]=[0,2]
for n,x,code in [('K4',K4,1),('P5',P5,1),('clique-no',wrong,5)]:
 for p,stop in [('exact',None),('work-short','work'),('construction-short','construction')]:
  add('grant-'+n+'-'+p,x,code,'grant',exact=True,stop=stop)
assert len(plans)==72
(out/'PLAN.json').write_text(json.dumps(plans,separators=(',',':'))+'\n')
(out/'GRAPH-NOTES.json').write_text(json.dumps(dict(Petersen_edges=E,colouring=c,triangles=tri,outer_odd_cycle=[0,1,2,3,4],claim='chi=3, no 3-clique, tight clique-colouring evidence unavailable'),indent=2)+'\n')
print('planned docs',len(plans),'offers',sum(len(p['observers']) for p in plans),'by group',[(g,sum(p['group']==g for p in plans)) for g in ['prior44','known','planted','grant']])
