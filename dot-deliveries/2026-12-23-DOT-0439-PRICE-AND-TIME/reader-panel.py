from panel import *
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
rows=[]
for k in (7,9,11,13):
 for treat in (0,1):
  pool={'p0':1}
  for i in range(1,k+1):pool[f'p{i}']=['tuple',[f'p{i-1}']*2]
  name=f'reader-{treat}-{k}';d=scalar(name,pool,f'p{k}' if treat else 'p0',['local','main.x'],grant=(0,0));d['builtin_pool']=[f'p{k}']
  raw=g(d);(out/(name+'.json')).write_bytes(raw);rows.append({'family':f'reader-{treat}','n':2**k,'name':name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
  name=f'reader-success-{treat}-{k}';d['start']=name;d['grant']={'W':2,'C':0};d['program']['definitions']['main']['sites']['r']=['literal','p0']
  raw=g(d);(out/(name+'.json')).write_bytes(raw);rows.append({'family':f'reader-success-{treat}','n':2**k,'name':name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
(out/'index.json').write_text(json.dumps(rows,indent=2)+'\n')
