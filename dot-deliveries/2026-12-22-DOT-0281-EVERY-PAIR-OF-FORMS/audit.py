"""Separate serialized-document structural check and ledger audit. No repo code."""
import hashlib,json
from collections import Counter
from pathlib import Path
D=Path(__file__).resolve().parent
manifest=json.loads((D/'INPUT_BINDINGS.json').read_text())
assert manifest==json.loads((D.parent/'public-inputs.json').read_text())
for r in manifest['files']:assert hashlib.sha256((D.parent/'inputs'/r['path']).read_bytes()).hexdigest()==r['sha256']
ix=json.loads((D/'INDEX.json').read_text())
def load(which):
 rows=[]
 for c in ix[which]:
  raw=(D/c['path']).read_bytes()
  assert hashlib.sha256(raw).hexdigest()==c['sha256'] and len(raw)==c['bytes']
  assert c['first']==len(rows)+1 and len(raw.splitlines())==c['last']-c['first']+1
  rows.extend(json.loads(x) for x in raw.splitlines())
 return rows
starts,ans=load('documents'),load('answers')
assert len(starts)==len(ans)==1215 and len({x['start'] for x in starts})==1215
table=json.loads((D/'TABLE.json').read_text())
role_rows=[r for r in table if r['outer'] not in ('TRIPLE','REPEAT')]
assert len(set((r['outer'],r['place'],r['inner']) for r in role_rows))==462
assert Counter(r['status'] for r in role_rows)=={'ALLOWED':420,'B14':9,'IMPOSSIBLE':33}
ds={x['start']:x for x in starts};aa={x['start']:x for x in ans}
def depth(x):
 return 0 if not isinstance(x,(dict,list)) else 1+max((depth(y) for y in (list(x.values()) if isinstance(x,dict) else x)),default=0)
seen_sites=0;call_positions=0
for doc,a in zip(starts,ans):
 assert doc['start']==a['start'];assert depth(doc)<65
 assert set(doc)==set('batch start context pool admissions offered grant declarations program selection builtin_pool'.split())
 assert set(doc['context'])==set('admission admission_map build descriptors export program schedule scope'.split())
 assert set(doc['grant'])=={'W','C'} and all(type(v)==int and v>=0 for v in doc['grant'].values())
 pool=doc['pool'];memo={};visiting=set();decl={**{'option':2,'order':3,'truth':2},**dict(doc['declarations'])}
 def value(k):
  assert k in pool and k not in visiting
  if k in memo:return memo[k]
  visiting.add(k);v=pool[k]
  if type(v)==int:assert v>=0;out=v
  elif v[0]=='tuple':out=('tuple',tuple(value(x) for x in v[1]))
  else:
   assert v[0]=='case' and decl[v[1]]==v[2] and 0<=v[3]<v[2];out=('case',v[1],v[3],value(v[4]))
  visiting.remove(k);memo[k]=out;return out
 for k in pool:value(k)
 assert len(set(memo.values()))==len(pool)
 assert set(doc['builtin_pool'])==set(pool) and len(doc['offered'])==1 and all(v in pool for v in doc['admissions'].values())
 p=doc['program'];defs=p['definitions'];assert p['entry']=='main' and doc['selection']==['main','entry',1] and len(defs['main']['parameters'])==1
 for d,f in defs.items():
  pars=f['parameters'];sites=f['sites'];assert len(pars)>=1 and len(pars)==len(set(pars)) and not set(pars)&set(sites) and 'entry' not in sites
  visited=set()
  def v(s,scope):
   global seen_sites,call_positions
   assert s in sites and s not in visited,(doc['start'],d,s)
   visited.add(s);seen_sites+=1;n=sites[s];t=n[0]
   if t=='local':assert n[1] in scope,(doc['start'],d,s,n,scope)
   elif t=='literal':assert n[1] in pool
   elif t=='let':v(n[1],scope);v(n[2],scope|{d+'.'+s})
   elif t=='case_of':
    assert n[2] in decl and len(set(x[0] for x in n[3]))==len(n[3]);nums={x[0] for x in n[3]};assert all(0<=x<decl[n[2]] for x in nums)
    assert n[4] is not None or nums==set(range(decl[n[2]]))
    v(n[1],scope)
    for j,(_,body) in enumerate(n[3]):v(body,scope|{d+'.'+s+'.b'+str(j)})
    if n[4] is not None:v(n[4],scope)
   elif t=='case':
    assert 0<=n[2]<decl[n[1]];v(n[3],scope)
   elif t=='call':
    assert n[1] in defs and len(n[2])==len(defs[n[1]]['parameters']) and len(n[2])>0 and len(set(n[2]))==len(n[2]);call_positions+=len(n[2])
    for x in n[2]:v(x,scope)
   elif t=='tuple':
    for x in n[1]:v(x,scope)
   elif t=='prim':
    assert n[1] in ('add','sub','compare') and len(n[2])==2
    for k in dict.fromkeys(n[2]):v(k,scope)
   else:
    assert t in ('length','get') and len(n)==(2 if t=='length' else 3)
    for x in n[1:]:v(x,scope)
  if 'root' in f:v(f['root'],{d+'.'+x for x in pars})
  else:
   assert len(f['rules'])==1
   for i,r in enumerate(f['rules']):
    pats=r['patterns'];assert len(pats)==len(pars) and all(x[0]=='var' for x in pats) and len({x[1] for x in pats})==len(pats);v(r['body'],{d+'.r'+str(i)+'.'+x[1] for x in pats})
  assert visited==set(sites)
 if a['end']=='B14':assert not a['events'] and a['available'] is None;continue
 rest=[doc['grant']['W'],doc['grant']['C']];first=rest[:];rows=Counter();ordinal=Counter()
 for i,e in enumerate(a['events']):
  assert e['before']==rest;ordinal[e['site']]+=1;assert ordinal[e['site']]==e['quote_ordinal']
  w,c=e['request']
  if e['outcome']=='paid':
   assert w<=rest[0] and c<=rest[1];rest=[rest[0]-w,rest[1]-c];rows[e['row']]+=1
  else:
   assert i==len(a['events'])-1
   assert e['outcome']==a['end']
   assert rest[0]<w if a['end']=='work' else rest[0]>=w and rest[1]<c
  assert rest==e['after']
 assert a['paid']==[x-y for x,y in zip(first,rest)] and a['available']==rest and a['rows']==dict(rows)
 if a['end']=='return':assert rest==[0,0]
for r in table:
 if r['status']=='IMPOSSIBLE':assert r['name'] is None;continue
 names=r['documents'];assert all(n in ds for n in names)
 if r['status']=='B14':assert len(names)==1 and aa[names[0]]['end']=='B14';continue
 F,W=aa[names[0]],aa[names[1]]
 assert F['end']=='return' and W['end']=='work';assert ds[names[1]]['grant']['W']==F['paid'][0]-1
 if len(names)==3:
  assert ds[names[2]]['grant']['C']==F['paid'][1]-1 and aa[names[2]]['end']=='construction'
 else:assert F['paid'][1]==0
 if r['outer']=='REPEAT':
  key='.'.join(r['target']);assert F['reaches'][key]==2
  assert F['open'][key]==(2 if r['place']=='open' else 1)
 elif 'target' in r:assert F['reaches']['.'.join(r['target'])]>0
print('19 exact source hashes; 1215 serialized starts, unique names, scope/tree/arity/pool/root controls; written sites',seen_sites,'call positions',call_positions)
print('462 role rows; exact paid-prefix/account/visit ledger; repeat markers; impossible negative construction rows PASS')
