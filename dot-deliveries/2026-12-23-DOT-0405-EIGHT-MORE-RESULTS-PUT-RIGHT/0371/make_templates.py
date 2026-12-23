import json,pathlib,glob,hashlib
inp=pathlib.Path('inputs/dot-deliveries');out=pathlib.Path('delivery/templates')
items=[('prime','0339','p2.json','PROGRAM-E3.json'),('groups','0346','start-C1-iso-1.json','PROGRAM.json'),('shortest','0348','examples/parallel.start.json','PROGRAM.json'),('pell','0353','reader/hand-positive.json','PROGRAM.json'),('smith','0354','reader/hand-snf.json','PROGRAM-snf.json'),('integer-obstruction','0354','reader/hand-ob.json','PROGRAM-ob.json'),('planarity','0359','reader/triangle.json','PROGRAM.json'),('polynomial','0360','reader/eisenstein-good.json','PROGRAM.json'),('code','0363','reader/hamming-plain.json','PROGRAM.json'),('code-extension','0363','reader/hamming-plain.json','PROGRAM-extension.json')]
rows=[]
for key,n,s,g in items:
 d=next(inp.glob('*-'+n+'-*'));a=json.loads((d/s).read_text());b=json.loads((d/g).read_text());program=b.get('program',b)
 if key!='code-extension': assert a['program']==program
 else:
  # Bound extension.py explicitly swaps graph and code declaration only.
  a['program']=program;a['declarations']=[['code',5]]
 pool=a['pool'];keep=set(a['builtin_pool'])
 for f in program['definitions'].values():
  for site in f['sites'].values():
   if site[0]=='literal':keep.add(site[1])
 def closure(k):
  v=pool[k]
  dep=[] if type(v)==int else v[1] if v[0]=='tuple' else [v[4]] if v[0]=='case' else []
  for d in dep:
   if d not in keep:keep.add(d);closure(d)
 for k in list(keep):closure(k)
 # Keep all actually named builtins and all literals, not old example root values. No new semantics.
 t={'program':program,'pool':{k:v for k,v in pool.items() if k in keep},'builtin_pool':a['builtin_pool'],'declarations':a['declarations']}
 f=out/(key+'.json');f.write_text(json.dumps(t,ensure_ascii=False,separators=(',',':'))+'\n');raw=f.read_bytes()
 rows.append(dict(name=key,template='templates/'+f.name,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),program_source=(d/g).as_posix().removeprefix('inputs/'),program_sha256=hashlib.sha256((d/g).read_bytes()).hexdigest(),start_source=(d/s).as_posix().removeprefix('inputs/'),start_sha256=hashlib.sha256((d/s).read_bytes()).hexdigest(),program_canonical_sha256=hashlib.sha256(json.dumps(program,sort_keys=True,separators=(',',':')).encode()).hexdigest()))
pathlib.Path('delivery/TEMPLATES.json').write_text(json.dumps(rows,indent=2)+'\n')
