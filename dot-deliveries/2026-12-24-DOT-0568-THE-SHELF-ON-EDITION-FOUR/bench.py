import pathlib,sys,json,importlib.util,statistics,hashlib
sys.set_int_max_str_digits(0)
q=pathlib.Path(sys.argv[1]).resolve()
spec=importlib.util.spec_from_file_location('shelf_driver',q/'delivery/run-shelf.py');s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
OPS=['mul','divmod','shl','shr','and','or','xor'];N=int(sys.argv[2])
bits=lambda x:max(1,x.bit_length())
def price(op,x,y):
 a,b=bits(x),bits(y);p=bits(2*(a+b+2));m=max(a,b)
 if op=='mul':R=a+b;T=R+8*p;gamma=a*b+2*R;c=bits(x*y)
 elif op=='divmod':
  R=a+4
  if not y:R=3;T=0;gamma=1;c=3
  elif a<b:T=8*p;gamma=R;c=R
  else:B=b+1;K=max(1,a-b+1);T=B+K+8*p;gamma=B+K*(B+1)+b+R;z,r=divmod(x,y);c=3+bits(z)+bits(r)
 elif op=='shl':
  if x==0:R=1;T=4*bits(2*(R+2));gamma=1;c=1
  else:R=a+2**b-1;T=4*bits(2*(R+2));gamma=b+R;c=a+y
 elif op=='shr':
  T=4*bits(2*(a+2))
  if b>bits(a):R=1;gamma=1;c=1
  else:R=max(1,a-(2**(b-1) if b>1 else 0));gamma=b+R;c=max(1,a-y)
 else:
  R=min(a,b) if op=='and' else m;T=4*p;gamma=R+1;c=bits(x&y if op=='and' else x|y if op=='or' else x^y)
 return (a+b+R+T+gamma,c)
def start(op,x,y,W,C,label):
 pool={'x':x};ky='x'
 if y!=x:pool['y']=y;ky='y'
 return {'batch':'bench','start':label,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':'x'},'offered':['h'],'grant':{'W':W,'C':C},'declarations':[],'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':{'a':['local','d.p'],'b':['literal',ky],'r':['prim',op,['a','b']]}}}},'selection':['d','r',1],'builtin_pool':[]}
x=(1<<N)-1;y=(1<<(N-1))+123
cases=[(op,x,3 if op in ('shl','shr') else y,'main') for op in OPS]
cases += [('divmod',x,(1<<(N//2-1))+7,'half'),('shl',0,y,'zero-shift'),('shl',x,y,'certified-shift'),('shr',x,y,'far-shift')]
results=[]
for op,x,y,label in cases:
 if label=='certified-shift':w,c=None,None;W,C=10**6,10**6
 else:w,c=price(op,x,y);W,C=w+3,c
 for rep in range(3):
  d=start(op,x,y,W,C,f'{op}-{N}-{label}-{rep}');b=json.dumps(d,separators=(',',':')).encode()
  z=s.capture([s.ev,d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],b,seconds=25,cap=64*1024*1024)
  end=z.pop('ending');z['ending_kind']=list(end or {})
  if end and 'result' in end:z['result_digest']=hashlib.sha256(json.dumps(end['result']).encode()).hexdigest()
  if end and 'stop' in end:z['stop']=end['stop']
  z.update(operation=op,width=N,variant=label,a=bits(x),b=bits(y),rep=rep,w=w,c=c,expected=(z['complete'] and (z['paid']==[w+3,c] if w is not None else z['paid']==[3,0] and z.get('stop',{}).get('axis')=='work')))
  results.append(z);print(op,N,label,rep,z['seconds'],z['paid'],z['expected'],flush=True)
(q/f'BENCH-{N}.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in results))
