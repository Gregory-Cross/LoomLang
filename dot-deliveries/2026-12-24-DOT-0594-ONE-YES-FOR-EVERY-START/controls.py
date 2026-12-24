"""Static benign text differences and synthetic plan changes, no C execution."""
import sys, pathlib, json, copy, hashlib, collections,time
q=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(q/'delivery/independent'));sys.path.insert(0,str(q/'tree/compiler/m2/machine'))
from canonical_writer import write,from_text
from rule_reader import parse,bind_source
from invariants import local_shape,plans,unscreened
from plan_walk import certify
import a1_emit
source=next((q/'inputs/dot-deliveries').glob('*0582*/STARTS.json'))
docs=json.loads(source.read_text());H=lambda v:hashlib.sha256(v).hexdigest()
def validate(doc,m):
 bind_source(doc,m);unscreened(m);local_shape(m,doc);plans(m);return certify(m)
counts=collections.Counter()
for doc in docs:
 name=doc['start'];raw=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
 base,_=a1_emit.emit(raw,'production');expect,_=from_text(doc,base)
 assert expect==base,name
 m=parse(base);m['source_parameters']={n:d['parameters'] for n,d in doc['program']['definitions'].items()};validate(doc,m)
 counts['healthy']+=1;print(json.dumps(dict(name=name,kind='healthy',equal=True,bytes=len(base),sha=H(base))))
 changes=[('leading-blank',b'\n'+base),('trailing-blank',base+b'\n'),('spacing',base.replace(b'if(!a1_step',b'if( !a1_step',1)),('label',base.replace(b'empty read source root',b'empty read source datum',1))]
 if b',ADD,' in base:changes.append(('arithmetic',base.replace(b',ADD,',b',SUB,',1)))
 for k,x in changes:
  assert x!=base;yes=x==write(m);counts['text_'+str(not yes)]+=1
  print(json.dumps(dict(name=name,kind=k,refused=not yes,bytes=len(x),sha=H(x))))
 # Modify private in-memory model only. The plan-bound writer does not use
 # supplied C body tokens. Each control mutates one canonical structural fact.
 rows=m['rows']; i=next(j for j,r in enumerate(rows[1:],1) if r['op']=='LOCAL')
 tests=[]
 def clone():return copy.deepcopy(m)
 def change(label,j,key,v):
  z=clone();assert z['rows'][j][key]!=v;z['rows'][j][key]=v;tests.append((label,z))
 change('binding',i,'binding',rows[i]['binding']+1)
 change('occupied',i,'dest',0)
 change('range',i,'dest',max(x[0] for x in m['bodies'].values())+1)
 j=next((j for j,r in enumerate(rows) if len(r['children'])>=2),None)
 if j is not None:change('ordered-child',j,'children',list(reversed(rows[j]['children'])))
 j=next((j for j,r in enumerate(rows) if r['op']=='ADD'),None)
 if j is not None:change('source-op',j,'op','SUB')
 for j,r in enumerate(rows):
  if j and r['op']=='LITERAL':
   change('literal-role',j,'literal','unused-label');break
 z=clone();F,t,l=z['bodies']['root'];z['bodies']['root']=(F+1,t,l);tests.append(('frame-width',z))
 z=clone();z['decl'].append(('unlisted-choice',2));tests.append(('declaration-count',z))
 for k,z in tests:
  try:validate(doc,z);refused=False
  except Exception:refused=True
  counts['plan_'+str(refused)]+=1
  print(json.dumps(dict(name=name,kind=k,refused=refused)))
 # Direct walk independently detects noncanonical occupied write even
 # without source/shape validator; other controls use full relation.
 for k in ('occupied','range','binding'):
  z=next(v for t,v in tests if t==k)
  try:certify(z);refused=False
  except Exception:refused=True
  counts['walk_'+str(refused)]+=1
  print(json.dumps(dict(name=name,kind='walk-'+k,refused=refused)))
print(json.dumps(dict(counts=counts)))
