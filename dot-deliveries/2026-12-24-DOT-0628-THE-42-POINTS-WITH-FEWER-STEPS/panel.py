import json,sys,hashlib,itertools
from pathlib import Path
from generate import catalogue,dist,K,rotate
q=Path(sys.argv[1]);w=Path(sys.argv[2]);root=q/'inputs/dot-deliveries/2026-12-24-DOT-0612-A-RAMSEY-GRAPH-CHECKED'
cat={int(p):x for p,x in json.loads((w/'prog/CATALOGUE.json').read_text()).items()}
edits0=[(4,5),(5,6),(6,7),(7,8),(13,14),(14,15),(15,16),(16,17),(23,24),(24,25),(30,31),(33,34),(39,40),(40,41),(41,42),(11,32)]
flips=[(0,1),(0,3),(10,31),(37,38),(1,40),(19,22),(21,22),(30,31),(31,32),(0,17)]
def graph(p,edits):
 r=cat[p]['rows'].copy()
 for i,j in edits:r[i]^=1<<j;r[j]^=1<<i
 return r
def compact(rs,alive):
 vs=[i for i in range(len(rs)) if alive>>i&1]
 return [sum(((rs[i]>>j)&1)<<h for h,j in enumerate(vs)) for i in vs]
def doc(cert,name,program):
 # Same data-only catalogue interner scheme as bound old writer. No evaluator import.
 p=json.loads(Path(program).read_text());pool=p['pool'];decoded={};memo={}
 def read(l):
  if l in decoded:return decoded[l]
  v=pool[l]
  if type(v) is int:k=('N',v)
  elif v[0]=='tuple':k=('T',tuple(read(x) for x in v[1]))
  elif v[0]=='case':k=('C',v[1],v[2],v[3],read(v[4]))
  else:raise ValueError(v)
  decoded[l]=k;return k
 for l in list(pool):
  k=read(l);assert k not in memo,(l,k);memo[k]=l
 def intern(v):
  if type(v)is int:k=('N',v);raw=v
  elif isinstance(v,list):
   labels=[intern(x) for x in v];k=('T',tuple(decoded[x] for x in labels));raw=['tuple',labels]
  else:raise ValueError(v)
  if k in memo:return memo[k]
  l='input'+str(len(pool));assert l not in pool;pool[l]=raw;memo[k]=l;decoded[l]=k;return l
 h=intern(cert); e=p['program']['entry']
 return dict(batch='ramsey628',start=name,context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'h':h},offered=['h'],builtin_pool=p['builtin_pool'],grant={'W':10**15,'C':10**15},declarations=p['declarations'],program=p['program'],selection=[e,'entry',1])
starts=w/'starts';starts.mkdir()
plans=[];cases=[]
def add(n,p,live,edits,mode,expect=None):
 F=graph(p,edits);k=cat[p]['k'];old=compact(F,live);nV=len(old)
 # host checks all forbidden subsets on live labels; cheap direct bit test, not program evaluation
 vs=[i for i in range(p) if live>>i&1];counts=[0,0];witness=[None,None]
 for v in itertools.combinations(vs,k):
  pairs=list(itertools.combinations(v,2))
  if all((F[i]>>j)&1 for i,j in pairs):counts[0]+=1;witness[0]=witness[0] or list(v)
  if all(not((F[i]>>j)&1) for i,j in pairs):counts[1]+=1;witness[1]=witness[1] or list(v)
 ans=0 if counts==[0,0] else (1 if counts[0] else 2)
 if expect is not None:assert (ans==0)==expect,(n,counts)
 cert=[p,live,F,[list(x) for x in sorted(edits)]]
 cases.append({'name':n,'p':p,'k':k,'n':nV,'live':live,'edits':sorted(edits),'F':F,'counts':counts,'host_witness':witness,'expected_healthy':ans==0,'scope':mode})
 for which in (['new','old'] if mode=='scale' else ['new']):
  prog=w/'prog/program.json' if which=='new' else root/'program/program.json'
  x=cert if which=='new' else [nV,k,k,old]
  name=n+'-'+which;d=doc(x,name,prog);b=json.dumps(d,separators=(',',':')).encode();(starts/(name+'.json')).write_bytes(b)
  plans.append({'name':name,'case':n,'which':which,'n':nV,'scope':mode,'observers':['ordinary','linked-exact'] if mode=='scale' else ['ordinary'],'start_sha':hashlib.sha256(b).hexdigest()})
# verify exact old final graph bound rows first
oldgraphs=json.loads((root/'program/GRAPHS.json').read_text())
orig=next(x['input'] for x in oldgraphs if x['name']=='n42-healthy')
assert compact(graph(43,edits0),((1<<43)-1)^1)==orig[3]
for n,p,E,alive in [(5,5,[],(1<<5)-1),(9,43,edits0,(1<<10)-2),(17,17,[],(1<<17)-1),(25,43,edits0,(1<<26)-2),(42,43,edits0,(1<<43)-2)]:
 add('n'+str(n),p,alive,E,'scale',True)
for (i,j) in flips:
 e=(i+1,j+1);E=set(edits0);E.symmetric_difference_update({e})
 add('flip'+str(i)+'-'+str(j),43,(1<<43)-2,sorted(E),'flip',(i,j) in [(1,40),(19,22),(21,22),(30,31),(31,32)])
# benign malformed representation checks at p5 (row mismatch, duplicate edge, reversed endpoint, live out of range)
for name,cert in [('wrong-row',[5,31,[18,4,10,20,9],[]]),('duplicate',[5,31,graph(5,[(0,1)]),[[0,1],[0,1]]]),('reversed',[5,31,graph(5,[(0,1)]),[[1,0]]]),('wide-live',[5,32,cat[5]['rows'],[]])]:
 d=doc(cert,name+'-new',w/'prog/program.json');b=json.dumps(d,separators=(',',':')).encode();(starts/(name+'-new.json')).write_bytes(b);plans.append({'name':name+'-new','case':name,'which':'new','n':5,'scope':'malformed','observers':['ordinary'],'start_sha':hashlib.sha256(b).hexdigest()})
(w/'CASES.json').write_text(json.dumps(cases,indent=2)+'\n');(w/'PLAN.json').write_text(json.dumps(plans,indent=2)+'\n')
print('scale/flip cases',[(x['name'],x['counts']) for x in cases]);print('plan',len(plans),sum(len(x['observers']) for x in plans))
