import pathlib,sys,importlib.util,json,hashlib
q=pathlib.Path(sys.argv[1]);w=pathlib.Path(sys.argv[2]);out=w/'mutants'
def load(p):
 spec=importlib.util.spec_from_file_location(p.stem,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
base=load(q/'delivery/short.py');ctrl=w/'controls';ns=dict((n,s)for n,s,_ in json.loads((ctrl/'negative.json').read_text()))
def args(case):
 if case=='shelf02':return (q/'delivery/shelf/02-larger-number.short').read_text()
 if case=='guard-map':case='guard'
 if case=='N4':return ns['N4']
 if case=='arity-control':return (ctrl/'range.short').read_text().replace('r = call sum a\na = local main.p','r = call sum a b\na = local main.p\nb = literal one')
 return (ctrl/(case+'.short')).read_text()
def result(m,t,field):
 try:
  x,line,c=m.expand(t)
  return {'accept':True,'field_sha':hashlib.sha256(m.raw(line if field=='map' else x)).hexdigest()}
 except m.Refusal as e:return {'accept':False,'diagnostic':str(e)}
rows=[]
for r in json.loads((out/'FILES.json').read_text()):
 p=out/(r['id']+'.py');assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'];m=load(p);t=args(r['case']);f='map' if r['case']=='guard-map' else 'document'
 a,b=result(base,t,f),result(m,t,f);v=(a!=b and (a['accept'] or b['accept']))
 rows.append({'fault':r['id'],'case':r['case'],'source_sha':hashlib.sha256(t.encode()).hexdigest(),'target':f,'baseline':a,'mutant':b,'detected':v})
print(json.dumps(rows,indent=2))
