import run as h,json,fcntl
r=h.work/'ref/evaluator';h.work=h.root/'terminal-work';h.work.mkdir(exist_ok=True)
rows=[]
for k,n in [('add',32),('sub',32),('add-short',32),('add',20000),('tuple',200),('decimal-minus',9),('decimal',9)]:
 raw=h.doc(k if k!='decimal-minus' else 'decimal',n,0);d=json.loads(raw)
 if k=='decimal-minus':d['start']='decimal-minus-9';d['pool']['a']=10**9-1;raw=json.dumps(d,separators=(',',':')).encode()
 with open(h.lock,'a') as l:
  fcntl.flock(l,fcntl.LOCK_EX);e=h.compile_bundle(raw)
  for ob in ['ordinary','linked-exact']:
   rp=h.run([r,d['batch']+'/'+d['start'],ob,'program-stdin',len(raw)],r.parent,12,raw);_,o,_=h.prepare(raw,ob);cp=h.native(e,o)
   row={'kind':k,'size':n,'observer':ob,'start_sha256':h.sha(raw),'equal':rp.returncode==cp.returncode==0 and rp.stdout==cp.stdout,'ref_digest':h.dig(rp),'native_digest':h.dig(cp)}
   for label,p in [('ref',rp),('native',cp)]:
    terminal=json.loads(p.stdout.splitlines()[-1]);row[label+'_kind']=terminal['kind'];row[label+'_projection_keys']=list(terminal.get('projection',{}))
   rows.append(row);(h.out/'terminal-audit.json').write_text(json.dumps(rows,indent=2)+'\n')
