import json,hashlib,pathlib,subprocess
P=pathlib.Path
root=P('q0560')
for l in (root/'TWIN.sha256').read_text().splitlines():
 h,p=l.split();assert hashlib.sha256(P(p).read_bytes()).hexdigest()==h
def doc(ed,name,s,pool,root='r',w=100000,c=100000):
 return {'batch':'reader560','start':name,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3a-pair' if ed=='e3' else 'a4-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'declarations':[],'grant':{'W':w,'C':c},'admissions':{'h':'x'},'offered':['h'],'builtin_pool':[],'pool':pool,'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':root,'sites':s}}},'selection':['d','r',1]}
def prim(ed,name,op,x,y,w=100000,c=100000):
 return doc(ed,name,{'a':['local','d.p'],'b':['literal','y'],'r':['prim',op,['a','b']]},{'x':x,'y':y},w=w,c=c)
cases=[]
for ed in ('e3','e4'):
 cases += [(ed,prim(ed,'add-edge','add',254,1),'0:result'),(ed,prim(ed,'add-over','add',255,1),'0:result' if ed=='e3' else '4:prefix'),(ed,prim(ed,'add-over-C0','add',255,1,c=0),'0:construction'),(ed,prim(ed,'add-over-W3','add',255,1,w=3),'0:work')]
 for n in (23,24):
  s={f'x{i}':['local','d.p'] for i in range(n)}
  s['r']=['tuple',list(s)]
  cases.append((ed,doc(ed,f'sites-{n+1}',s,{'x':7}),'0:result' if n==23 else '2:empty'))
 for n in (23,24):
  d=doc(ed,f'rootwalk-{n+1}',{'r':['local','d.p']},{'v':7,'x':['tuple',['v']*n]})
  cases.append((ed,d,'0:result' if n==23 else '2:empty'))
cases += [('e4',prim('e4','mul-edge','mul',127,2),'0:result'),('e4',prim('e4','mul-over','mul',128,2),'4:prefix'),('e4',prim('e4','mul-over-C0','mul',128,2,c=0),'0:construction'),('e4',prim('e4','divmod-short-over','divmod',256,512),'4:prefix'),('e4',prim('e4','divmod-short-over-C0','divmod',256,512,c=0),'0:construction'),('e4',prim('e4','divmod-zero-wide','divmod',256,0),'0:result')]
for ed,d,want in cases:
 raw=json.dumps(d,separators=(',',':')).encode();name=d['start']
 p=root/'reader'/f'{ed}-{name}.json';p.write_bytes(raw)
 exe=root/('twin-'+ed)/'evaluator'
 z=subprocess.run([str(exe),d['batch']+'/'+name,'ordinary','program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=5)
 lines=z.stdout.splitlines(); last={}
 if lines:
  try:last=json.loads(lines[-1])
  except ValueError:pass
 if z.returncode==0:
  proj=last.get('projection',{})
  typ='result' if 'result' in proj else proj.get('stop',{}).get('axis','other')
 else:typ='prefix' if lines else 'empty'
 actual=f'{z.returncode}:{typ}'
 print(ed,name,'want='+want,'got='+actual,'match='+str(actual==want),'lines='+str(len(lines)),'sha='+hashlib.sha256(z.stdout).hexdigest(),'err='+z.stderr.decode(errors='replace').strip()[:160],flush=True)
