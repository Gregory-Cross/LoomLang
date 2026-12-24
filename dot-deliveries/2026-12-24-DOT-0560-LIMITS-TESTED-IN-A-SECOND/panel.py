"""Frozen small boundary documents. Records kept only transiently for digests/prefix comparison."""
import pathlib,sys,json,hashlib,subprocess,copy,time,os
q=pathlib.Path(__file__).resolve().parents[1]
def base(ed,name,sites=None,pool=None):
 return {'batch':'dot560','start':name,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair' if ed=='e4' else 'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool or {'x':1},'admissions':{'h':'x'},'offered':['h'],'builtin_pool':[],'grant':{'W':100000,'C':100000},'declarations':[],'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':sites or {'r':['local','d.p']}}}},'selection':['d','r',1]}
def raw(d):return json.dumps(d,separators=(',',':')).encode()+b'\n'
def depth(x):
 if isinstance(x,dict):return 1+max(map(depth,x.values()),default=0)
 if isinstance(x,list):return 1+max(map(depth,x),default=0)
 return 0
def width_case(op,w,scenario='ample'):
 y=0;x=2**(w-1)
 if op in ('sub','mul'):y=1;x=2**w-1 if op=='sub' else x
 if op=='and':y=x
 if op=='shr':x=2**w;y=1
 if op=='shl':x=1;y=w-1
 if op=='div-short':y=2**w
 if op=='div-quotient':y=1
 if op=='div-remainder':y=2**(w-1)+1;x=2*y-1
 if op=='div-zero':y=0
 p={'x':x};label='x' if x==y else 'y'
 if label=='y':p['y']=y
 prim='divmod' if op.startswith('div-') else op
 d=base('e4',f'{op}-{w}-{scenario}',{'r':['prim',prim,['a','b']],'a':['local','d.p'],'b':['literal',label]},p)
 if scenario=='work-short':d['grant']['W']=5
 if scenario=='construction-short':d['grant']['C']=0
 if scenario in ('before-quote','hold','commit'):d['context']['schedule']={'after':scenario,'selection':['d','r',1],'cause':'planned'}
 return d
def common(ed):
 for size in (4095,4096,4097):
  d=base(ed,f'input-{size}');b=raw(d);yield d['start'],b+b' '*(size-len(b)),0 if size<=4096 else 2,'bytes'
 for n in (11,12,13):
  found=None
  for k in range(6):
   for end in (['var','v'],['con','option',0,[]]):
    p=end
    for _ in range(k):p=['con','option',1,[p]]
    d=base(ed,f'depth-{n}')
    d['program']['definitions']['f']={'parameters':['q'],'rules':[{'patterns':[p],'body':'a'}],'sites':{'a':['literal','x']}}
    if depth(d)==n:found=d;break
   if found:break
  assert found and depth(found)==n,(n,depth(found) if found else None)
  yield found['start'],raw(found),0 if n<=12 else 2,'depth'
 for n in (23,24,25):
  sites={'r':['local','d.p']}
  for i in range(n-1):
   a=f'v{i}';sites[a]=sites['r'];sites['r']=['length',a]
  d=base(ed,f'occurrences-{n}',sites)
  yield d['start'],raw(d),0 if n<=24 else 2,'occurrence'
  d=base(ed,f'root-walk-{n}',pool={'x':['tuple',['y']*(n-1)],'y':1})
  yield d['start'],raw(d),0 if n<=24 else 2,'root-walk'
  d=base(ed,f'reserved-grounds-{n}',pool={'x':1,'b':['case','und',1,0,'x']})
  d['builtin_pool']=['b']*n
  yield d['start'],raw(d),2,'reserved-ground'
 # reserved traversal distinct labels, each no ground (steps reset)
 for n in (23,24,25):
  pool={'x':0};pool.update({f'z{i}':i+1 for i in range(n)})
  d=base(ed,f'reserved-visits-{n}',pool=pool);d['builtin_pool']=[f'z{i}' for i in range(n)]
  yield d['start'],raw(d),0 if n<=24 else 2,'reserved-visits'
def full(ed):
 yield from common(ed)
 if ed=='e4':
  for op in ('add','sub','mul','div-short','div-quotient','div-remainder','shl','shr','and','or','xor'):
   for w in (7,8,9):
    d=width_case(op,w);yield d['start'],raw(d),0 if w<=8 else 4,'digits'
  for sc in ('work-short','construction-short','before-quote','hold','commit'):
   for op in ('mul','div-short','div-quotient','div-remainder'):
    d=width_case(op,9,sc);yield d['start'],raw(d),4 if sc=='commit' else 0,'precedence'
  d=width_case('div-zero',9);yield d['start'],raw(d),0,'zero-share'
def capture(path,b,seconds=3):
 d=json.loads(b);key=d.get('fixture_key',d['batch']+'/'+d['start'])
 if 'reading' in d:key+='/'+d['reading']
 t=time.monotonic();p=subprocess.run([str(path),key,'ordinary','program-stdin',str(len(b))],input=b,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=seconds)
 return p.returncode,p.stdout,p.stderr.decode(errors='replace'),time.monotonic()-t
def report(name,raw,want,group,path,official=None):
 rc,out,err,secs=capture(path,raw);z={'case':name,'group':group,'sha256':hashlib.sha256(raw).hexdigest(),'expected':want,'exit':rc,'bytes':len(out),'stdout_sha256':hashlib.sha256(out).hexdigest(),'diagnostic':err[:400],'seconds':secs}
 rows=[]
 try:rows=[json.loads(x) for x in out.splitlines()]
 except ValueError:pass
 if rows:
  z['lines']=len(rows);z['last_kind']=rows[-1].get('kind')
  if z['last_kind']=='public-projection':
   projection=rows[-1].get('projection',{});z['end']=list(projection);z['stop']=projection.get('stop',{}).get('axis',projection.get('stop',{}).get('cause'))
 if official:
  o,b,e,_=capture(official,raw)
  z['official_exit']=o;z['prefix_exact']=b.startswith(out);z['same_bytes']=b==out;z['official_stdout_sha256']=hashlib.sha256(b).hexdigest()
 return z
if __name__=='__main__':
 ed=sys.argv[1];tests=list(full(ed));print('PANEL',ed,len(tests),hashlib.sha256(b''.join(hashlib.sha256(z[1]).digest() for z in tests)).hexdigest(),file=sys.stderr)
 for n,b,w,g in tests:
  z=report(n,b,w,g,q/('twin-'+ed)/'evaluator',q/('official-'+ed));print(json.dumps(z,separators=(',',':')),flush=True)
