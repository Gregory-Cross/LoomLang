import corrected as c
h=c.h
h.work=h.root/'controls-work';h.work.mkdir(exist_ok=True)
import fcntl,json
def pattern(n,typ):
 d=c.getdoc('rules',3,0);d['start']=f'{typ}-{n}'
 f=d['program']['definitions']['f'];sites=d['program']['definitions']['d']['sites']
 if typ=='deep':
  pat=['var','v'];last='a'
  for j in range(n):
   name=f'case{j}';d['pool'][name]=['case','a',3,0,last];last=name;pat=['con','a',0,[pat]]
  d['pool'].pop('x');sites['s']=['literal',last]
  f['rules']=[{'patterns':[pat],'body':'b0'},{'patterns':[['var','v']],'body':'b1'}]
  f['sites']={'b0':['local','f.r0.v'],'b1':['local','f.r1.v']}
 else:
  sites={f'x{j}':['local','d.p'] for j in range(n)};sites['r']=['call','f',list(sites)]
  d['program']['definitions']['d']['sites']=sites
  d['pool'].pop('x');f['parameters']=[f'p{i}' for i in range(n)]
  f['rules']=[{'patterns':[['var','v0' if typ=='repeat' else f'v{i}'] for i in range(n)],'body':'b0'}]
  f['sites']={'b0':['local','f.r0.v0']}
 return d
with open(h.lock,'a') as l:
 fcntl.flock(l,fcntl.LOCK_EX);ref=h.build_ref()
for typ in ('deep','wide','repeat'):
 for n in (2,8,16):c.one(ref,pattern(n,typ),'pattern-controls')
data=json.loads((h.inp/'compiler/m2/editions/E3/byte-cases.json').read_bytes())
for n,r in enumerate(data['reports']):c.one(ref,r['offer'],'pre-entry-controls')
