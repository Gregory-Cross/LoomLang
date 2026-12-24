"""Independent page-derived arithmetic oracle and reproducible program generator.
Only public start documents and public expected summaries are emitted."""
import random,json,itertools,hashlib
OPS=['iadd','isub','imul','idivmod','icompare','ineg','iabs']
bits=lambda z:max(1,abs(z).bit_length())
def calc(op,x,y=None):
 a=bits(x);b=bits(y) if y is not None else 0;m=max(a,b);alpha=a+b;p=bits(2*(alpha+2));row=op+'.integer'
 if op in ('iadd','isub'):
  same=(x<0)==(y<0);sumrow=same if op=='iadd' else not same
  z=x+y if op=='iadd' else x-y;R=m+sumrow;T=4*p;g=2*R;c=bits(z);row=op+('.sum' if sumrow else '.difference')
 elif op=='imul':z=x*y;R=a+b;T=8*p;g=2*(a*b+a+b);c=bits(z)
 elif op=='idivmod':
  if y==0:return 'undefined.0(⟨⟩)',alpha+1,0,op+'.undefined'
  q0,r=divmod(x,abs(y));q=q0 if y>0 else -q0;z=f'⟨{q},{r}⟩';c=3+bits(q)+bits(r)
  if a<b and x>=0:R=a+4;T=8*p;g=R;row=op+'.short'
  elif a<b:R=b+4;T=4*p;g=2*b+4;row=op+'.short-negative'
  else:
   K=a-b+1;B=b+1;N=2*B+2*K*(3*B+1)+2*b+3
   if x<0:R=a+5;T=B+10*p;g=N+1;row=op+'.funded-negative'
   else:R=a+4;T=B+8*p;g=N;row=op+'.funded'
 elif op=='icompare':
  z=f'order.{0 if x<y else 1 if x==y else 2}(⟨⟩)';R=3;T=4*p;g=1 if (x<0)!=(y<0) or a!=b else 1+2*m;c=2;row=op+('.header' if g==1 else '.digits')
 else:z=-x if op=='ineg' else abs(x);R=a;T=2*p;g=a;c=a
 return z,alpha+R+T+g,c,row
def doc(name,op,x,y,spelling=False):
 def form(n):
  if n<0:
   return ['negative',bits(n),format(-n,'b')[::-1]] if spelling else ['negative',-n]
  return n
 pool={'x':form(x)};sites={'a':['local','d.p']};args=['a']
 if y is not None:
  if y!=x:pool['y']=form(y)
  sites['b']=['literal','x' if y==x else 'y'];args.append('b')
 sites['r']=['prim',op,args]
 return {'batch':'dot0534','start':name,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'trial-integers'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':'x'},'offered':['h'],'builtin_pool':[],'grant':{'W':1,'C':1},'declarations':[],'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'sites':sites,'root':'r'}}},'selection':['d','r',1]}
def programs():
 for op in OPS:
  for x in range(-9,10):
   for y in (range(-9,10) if op not in ('ineg','iabs') else [None]):yield 'grid',op,x,y
 rng=random.Random(534)
 def draw():
  if rng.randrange(4)==0:return rng.randrange(-9,10)
  n=rng.choice([1,2,3,7,8,9,15,16,17,31,32,33,63,64,65,127,128]);v=rng.choice([2**n-1,2**n,2**n+1,rng.getrandbits(n)])
  return (-1 if rng.randrange(2) else 1)*v
 for i in range(10000):
  op=OPS[rng.randrange(len(OPS))];x=draw();y=None if op in ('ineg','iabs') else rng.choice([0,x,-x,draw(),draw()]);yield 'draw',op,x,y
def stream():
 for i,(suite,op,x,y) in enumerate(programs()):
  z,w,c,row=calc(op,x,y);d=doc(str(i),op,x,y,bool(i%2));arity=1 if y is None else 2;pref=1+arity;total=[pref+w,c]
  scenarios=[('ample',total[0]+100,c+100,None,None),('exact',*total,None,None),('work-low',total[0]-1,c,None,'work')]
  if c:scenarios.append(('construction-low',total[0],c-1,None,'construction'))
  scenarios.append(('entry-cut',0,c,None,'work'))
  scenarios.append(('operand-cut',pref-1,c,None,'work'))
  for k,site in enumerate(['entry','a']+(['b'] if y is not None else [])+['r']):
   for after in ['before-quote','hold','commit']:scenarios.append((site+'-'+after,*total,(site,after,k),None))
  for label,W,C,sched,cut in scenarios:
   d['grant']={'W':W,'C':C};d['context']['schedule']='no-external-interruption' if sched is None else {'selection':['d',sched[0],1],'after':sched[1],'cause':'test'}
   if sched:
    site,after,k=sched;paid=total if site=='r' and after=='commit' else [k+(after=='commit'),0];end={'stop':{'cause':'test'}}
   elif cut:
    paid=[0 if label=='entry-cut' else pref-1 if label=='operand-cut' else pref,0];end={'stop':{'axis':cut}}
   else:paid=total;end={'result':z}
   selected=[w,c] if paid==total else [0,0];available=[W-paid[0],C-paid[1]]
   for o in ['ordinary','linked-exact']:
    projection={**end,'later_readable_state':{},'public_actions':[]}
    if o=='linked-exact':projection.update(selected_debit=selected,available=available)
    # Python exact integer rendering transmitted as canonical text string, not JS lossy Number
    yield {'suite':suite,'name':str(i),'op':op,'scenario':label,'row':row,'observer':o,'doc':json.dumps(d,separators=(',',':')),'expected':json.dumps(projection,ensure_ascii=False,separators=(',',':'),sort_keys=True),'paid':paid}
if __name__=='__main__':
 for t in stream():print(json.dumps(t,separators=(',',':'),ensure_ascii=False))
