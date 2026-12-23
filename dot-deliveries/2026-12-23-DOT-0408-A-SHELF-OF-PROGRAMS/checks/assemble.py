import json,pathlib,hashlib
P=pathlib.Path(__file__).resolve().parents[1]
I=P/'inputs/dot-deliveries'
E=next(I.glob('*0375*')); G=next(I.glob('*0371*')); C=next(I.glob('*0393*'))
D=P/'delivery/examples'
def read(p):return json.loads(p.read_text())
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def decode(pool,k):
 v=pool[k]
 if type(v) is int:return v
 if v[0]=='tuple':return [decode(pool,a) for a in v[1]]
 if v[0]=='case':return {'case':v[1],'number':v[3],'payload':decode(pool,v[4])}
 raise ValueError(v)
er={x['start']:x for x in map(json.loads,(E/'RUNS.jsonl').read_text().splitlines())}
gr={x['key']:x for f in ('PANEL-RUN.log','SUPPLEMENT.log') for x in map(json.loads,(G/f).read_text().splitlines())}
rows=[]; sources=[]
def add(name,t,inputs,kind,origin):
 d=D/name;d.mkdir()
 write(d/'program.json',t); answers=[]
 for n,inp,out,price in inputs:
  write(d/f'{n}.json',inp)
  answers.append({'input':f'{n}.json','ending':out,'paid':price,'sha256':sha(d/f'{n}.json')})
 write(d/'answers.json',answers)
 rows.append({'name':name,'kind':kind,'program_sha256':sha(d/'program.json'),'answers_sha256':sha(d/'answers.json')})
 sources.append({'name':name,'origin':origin})
def ex(name,keys):
 xs=[read(E/'starts'/f'{k}.json') for k in keys]
 d=xs[0]; pool=d['pool']; keep=set(d['builtin_pool'])
 for v in d['program']['definitions'].values():
  for site in v['sites'].values():
   if site[0]=='literal':keep.add(site[1])
 def visit(k):
  v=pool[k]
  if isinstance(v,list):
   a=v[1] if v[0]=='tuple' else [v[4]]
   for x in a:
    if x not in keep:keep.add(x);visit(x)
 for k in list(keep):visit(k)
 t={k:d[k] for k in ('program','declarations','builtin_pool')}
 t['pool']={k:v for k,v in pool.items() if k in keep}
 ins=[]
 for i,(k,x) in enumerate(zip(keys,xs),1):
  assert x['program']==d['program'] and x['declarations']==d['declarations']
  r=er[k]; assert r['pass']; out={key:v for key,v in r['projection'].items() if key in ('result','stop','failure')}
  ins.append((f'input-{i}',{'data':decode(x['pool'],x['admissions']['input']),'grant':x['grant']},out,r['paid']))
 add(name,t,ins,'value',{'packet':'0375 reviewed exercises','files':[f'starts/{k}.json' for k in keys],'prices':'RUNS.jsonl'})
ex('01-add-and-budget',['e01-three','e05-work-0'])
ex('02-larger-number',['e02-2','e02-9'])
ex('03-recursive-sum',['e03-0','e03-3'])
ex('04-tuple-sum',['e04-0','e04-1'])
ex('05-first-rule',['e06-0','e06-1'])
ex('06-double-witness',['e07-6-3','e07-6-2'])
ex('07-total-witness',['e10-0','e10-1'])
def gal(name,kind,keys,extra=None,corrected=None):
 t=read(G/'templates'/f'{kind}.json')
 t={k:t[k] for k in ('program','declarations','builtin_pool','pool')}
 if corrected:
  pp=read(C/corrected/'PROGRAM.json');assert t['program']==pp.get('program',pp)
 ins=[]
 for i,k in enumerate(keys,1):
  d=read(G/'examples'/f'{k}.json');r=gr[k]
  out={'result':r['expected'] if r['status']=='SHOWN' else 'truth.0(⟨⟩)'}
  ins.append((f'input-{i}',{'data':d,'grant':{'W':1000000,'C':1000000}},out,r['price']))
 if extra:
  d=read(G/'examples/06-multi-prime.json');d['question']['coefficients']=[1,0,-7,3,1]
  r=next(x for x in map(json.loads,(C/'0360/R1-MODEL-REPLAY.jsonl').read_text().splitlines()) if x['key']=='two-prime-genuine')
  ins.append(('input-2',{'data':d,'grant':{'W':1000000,'C':1000000}},{'result':r['result']},[r['W'],r['C']]))
 add(name,t,ins,kind,{'packet':'0371 reviewed gallery templates (not runtime wrapper)','files':[f'examples/{k}.json' for k in keys], 'template':f'templates/{kind}.json','prices':'PANEL-RUN.log / SUPPLEMENT.log','corrected':corrected,'new-genuine-multi-prime':bool(extra)})
gal('08-prime-proof-tree','prime',['01-prime7','01-prime7-false'])
gal('09-shortest-walk','shortest',['02-distance','02-distance-false'])
gal('10-pell-least-solution','pell',['03-pell','03-pell-false'])
gal('11-planar-triangle','planarity',['05-planar','05-planar-false'],corrected='0359')
gal('12-irreducible-polynomial','polynomial',['06-eisenstein'],extra=True,corrected='0360')
gal('13-code-distance','code',['07-code','07-code-false'],corrected='0363')
write(D/'catalogue.json',rows);write(P/'delivery/SELECTION-PROVENANCE.json',sources)
print(len(rows),'examples',sum(len(read(D/r['name']/'answers.json')) for r in rows),'inputs')
