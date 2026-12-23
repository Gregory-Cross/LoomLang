import run as h,json,fcntl
r=h.work/'ref/evaluator';h.work=h.root/'borrow-work';h.work.mkdir(exist_ok=True)
rows=[]
for n in [31,32,33,64]:
 d=json.loads(h.doc('sub',n,0));d['start']=f'borrow-{n}';d['pool']['a']=2**n;raw=json.dumps(d,separators=(',',':')).encode()
 with open(h.lock,'a') as l:
  fcntl.flock(l,fcntl.LOCK_EX);e=h.compile_bundle(raw)
  for ob in ['ordinary','linked-exact']:
   p=h.run([r,d['batch']+'/'+d['start'],ob,'program-stdin',len(raw)],r.parent,12,raw);_,o,_=h.prepare(raw,ob);c=h.native(e,o)
   rows.append({'n':n,'observer':ob,'input_sha256':h.sha(raw),'ref':h.dig(p),'native':h.dig(c),'equal':p.returncode==c.returncode==0 and p.stdout==c.stdout})
   (h.out/'borrow.json').write_text(json.dumps(rows,indent=2)+'\n')
