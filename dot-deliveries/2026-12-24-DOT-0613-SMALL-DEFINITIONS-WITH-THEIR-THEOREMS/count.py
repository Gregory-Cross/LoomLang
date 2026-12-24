import pathlib,json,collections,sys,hashlib
q=pathlib.Path(sys.argv[1]); names=collections.Counter();ops=collections.Counter();rows=[]
for x in sorted(q.rglob('*.json')):
 if 'examples' not in x.parts and 'dot-deliveries' not in x.parts:continue
 try:d=json.loads(x.read_text());D=d['program']['definitions']
 except (KeyError,TypeError,ValueError):continue
 if not isinstance(D,dict):continue
 rows.append((str(x.relative_to(q)),hashlib.sha256(x.read_bytes()).hexdigest()))
 for n,b in D.items():
  names[n]+=1
  for v in b.get('sites',{}).values():
   if v[0]=='prim':ops[v[1]]+=1
print(json.dumps(dict(program_files=rows,definitions=names,primitives=ops),indent=2))
