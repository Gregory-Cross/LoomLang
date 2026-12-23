"""Independent static validation for the written finite panel (not installed admission)."""
import json,pathlib,collections
P=pathlib.Path(__file__).parent
D=[json.loads(x) for x in (P/'DOCUMENTS.jsonl').read_text().splitlines()]
sites_total=0;root_walks=0
for d in D:
 assert set(d)=={'batch','start','context','pool','admissions','offered','grant','declarations','program','selection','builtin_pool'}
 defs=d['program']['definitions'];choices={'option':2,'order':3,'truth':2}
 for name,k in d['declarations']:
  assert name not in choices and not any(c in name for c in '.(),⟨⟩')
  choices[name]=k
 literals=[]
 for f,body in defs.items():
  pars=body['parameters'];sites=body['sites']
  assert pars and len(set(pars))==len(pars) and not set(pars)&set(sites)
  assert all(x and '.' not in x and x!='entry' for x in [*pars,*sites])
  seen=set()
  def walk(o,env):
   assert o in sites and o not in seen,(d['start'],f,o)
   seen.add(o);n=sites[o];k=n[0]
   if k=='literal':literals.append(n[1]);assert n[1] in d['pool']
   elif k=='local':assert n[1] in env,(d['start'],n,env)
   elif k=='call':
    assert n[1] in defs and len(n[2])==len(defs[n[1]]['parameters'])>0
    for ch in n[2]:walk(ch,env)
   elif k=='tuple':
    for ch in n[1]:walk(ch,env)
   elif k=='case':
    assert n[1] in choices and 0<=n[2]<choices[n[1]]
    walk(n[3],env)
   elif k=='prim':
    assert n[1] in ('add','sub','compare') and len(n[2])==2
    for ch in dict.fromkeys(n[2]):walk(ch,env)
   elif k in ('get','length'):
    for ch in n[1:]:walk(ch,env)
   elif k=='let':
    walk(n[1],env);walk(n[2],env|{f+'.'+o})
   elif k=='case_of':
    assert n[2] in choices and d['context']['descriptors']['profile']=='a3b-pair'
    walk(n[1],env);nums=[j for j,_ in n[3]]
    assert len(set(nums))==len(nums) and all(0<=j<choices[n[2]] for j in nums)
    assert n[4] is not None or len(nums)==choices[n[2]]
    for j,(_,ch) in enumerate(n[3]):walk(ch,env|{f+'.'+o+'.b'+str(j)})
    if n[4] is not None:walk(n[4],env)
   else:raise AssertionError(k)
  if 'root' in body:walk(body['root'],{f+'.'+x for x in pars})
  else:
   assert body['rules'] and d['context']['descriptors']['profile']=='a3b-pair'
   for j,r in enumerate(body['rules']):
    assert len(r['patterns'])==len(pars)
    names=set()
    def pattern(p):
     if p[0]=='var':
      assert p[1] not in names;names.add(p[1])
     else:
      assert p[0]=='con' and p[1] in choices and 0<=p[2]<choices[p[1]] and len(p[3])<=1
      for sub in p[3]:pattern(sub)
    for p in r['patterns']:pattern(p)
    walk(r['body'],{f+'.r'+str(j)+'.'+x for x in names})
  assert seen==set(sites)
  sites_total+=len(seen)
 assert len(defs[d['program']['entry']]['parameters'])==1
 catalogue=d['pool'];done={};active=set()
 def cv(k):
  assert k in catalogue and k not in active
  if k in done:return done[k]
  active.add(k);x=catalogue[k]
  if type(x) is int:assert x>=0;v=('n',x)
  elif x[0]=='tuple':v=('t',tuple(cv(k) for k in x[1]))
  else:
   assert x[0]=='case';v=('c',x[1],x[2],x[3],cv(x[4]))
  active.remove(k);done[k]=v;return v
 for k in catalogue:cv(k)
 assert len(set(done.values()))==len(done)
 def rootcheck(k):
  global root_walks
  root_walks+=1;x=catalogue[k]
  if type(x) is int:return
  if x[0]=='tuple':
   for ch in x[1]:rootcheck(ch)
  else:
   assert choices[x[1]]==x[2] and 0<=x[3]<x[2];rootcheck(x[4])
 for k in [d['admissions'][a] for a in d['offered']]+literals+d['builtin_pool']:rootcheck(k)
 assert d['selection']==['d','entry',1] and d['context']['schedule']=='no-external-interruption'
 assert set(d['grant'])==({'W'} if d['start']=='A12' else {'W','C'})
print('PASS',len(D),'documents;',sites_total,'written sites;',root_walks,'root-path visits; finite authored shape audit only')
