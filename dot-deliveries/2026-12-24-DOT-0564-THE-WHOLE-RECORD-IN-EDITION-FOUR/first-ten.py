import sys,pathlib,json,hashlib
q=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(q/'delivery/code'))
import reader,static_plus,machine
for i in range(10):
 p=q/'panel'/f'p{i}';d=json.loads(p.with_suffix('.json').read_bytes());b=p.with_suffix('.c').read_bytes()
 try:
  m=static_plus.check(reader.read(b,d),d);ma=machine.Machine(m,d);events,end,sample,n=ma.run()
  for obs in ['ordinary','linked-exact']:
   r=ma.printer.render(obs,end,sample);z=r.splitlines(keepends=True);print(json.dumps(dict(i=i,obs=obs,bytes=len(r),sha256=hashlib.sha256(r).hexdigest(),lines=len(z),first10=hashlib.sha256(b''.join(z[:10])).hexdigest())))
 except Exception as e:print(json.dumps(dict(i=i,error=str(e))))
