"""Lead translation of independently frozen reader pseudocode.
No production emitter. Reuse the original written JSON DSL only."""
import jobs
from jobs import *
import copy
x,y,n,i,a,b,s,r,m,p,q,t,z,lo,hi=V('x','y','n','i','a','b','s','r','m','p','q','t','z','lo','hi')
def guard(other):
 return EQ(x,zero,y,EQ(y,zero,x,EQ(x,one,one,EQ(y,one,one,other))))
def reader_program(job,arm):
 if job in ('gcdguard','gcdlarge'):
  if arm.startswith('sub'):return {'main':input_fields('x','y')(C('gcd',x,y)),'gcd':F('x y',guard(Q(x,y,C('gcd',x,S(y,x)),x,C('gcd',S(x,y),y))))}
  if arm=='div4':return {'main':input_fields('x','y')(C('gcd',x,y)),'gcd':F('x y',guard(C('gcd',y,snd(O('divmod',x,y)))))}
  if arm=='double4':
   return {'main':input_fields('x','y')(C('gcd',x,y)),
    'gcd':F('x y',guard(C('gcd',y,C('rem',x,y)))),
    'rem':F('x y',LT(x,y,x,C('rem',S(x,C('largest',x,y)),y))),
    'largest':F('x y',B('z',A(y,y),LE(z,x,C('largest',x,z),y)))}
 if job=='readerones':
  if arm.startswith('tuple'):return jobs._original_program('ones',False)
  if arm=='shift4':return jobs._original_program('ones',True)
  if arm=='groups4':
   return {'main':input_fields('x','m')(C('group',x,m,zero,one,Z(m))),
    'group':F('x m i s n',LT(i,n,B('p',G(m,i),C('group',A(O('and',x,p),O('and',O('shr',x,s),p)),m,A(i,one),A(s,s),n)),x))}
 if job=='readermember':
  if arm=='scan4':return jobs._original_program('membership',False)
  if arm=='packed4':return jobs._original_program('membership',True)
  if arm=='dense4':return {'main':input_fields('x','p')(LT(p,Z(x),G(x,p),zero))}
  if arm=='literal4':return {'main':F('input',EQ(L('input'),zero,one,EQ(L('input'),two,one,EQ(L('input'),N(5),one,zero))))}
 if job=='testclear':return jobs._original_program('testset',arm=='B4')
 raise ValueError((job,arm))
def reader_case(job,n,arm):
 if job=='gcdguard':v=[3*n+1,n];w=math.gcd(*v)
 elif job=='gcdlarge':v=[257,16];w=math.gcd(*v)
 elif job=='readerones':
  bits=[i%2 for i in range(n)];word=sum(a<<i for i,a in enumerate(bits));w=word.bit_count()
  if arm.startswith('tuple'):v=bits
  elif arm=='shift4':v=word
  else:
   masks=[]
   s=1
   while s<n:
    masks.append(sum(((1<<s)-1)<<i for i in range(0,n,2*s)));s*=2
   v=[word,masks]
 elif job=='readermember':
  p=n;items=[0,2,5];w=int(p in items)
  v=p if arm=='literal4' else [items,p] if arm=='scan4' else [37,p] if arm=='packed4' else [[int(i in items) for i in range(6)],p]
 elif job=='testclear':
  p=17;word=sum(1<<i for i in range(32) if i%2==0)|1<<31;v=[word if arm=='B4' else [(word>>i)&1 for i in range(32)],p];w=[0,word|(1<<p)]
 else:raise ValueError(job)
 return v,render(w)
# Reuse exact source JSON assembler; temporarily supply alternate abstract
# program and independent input recipe. Primary frozen functions unchanged.
jobs._original_program=jobs.program;jobs._original_case=jobs.case
def build(job,n,arm,ctrl):
 oldp,oldc=jobs.program,jobs.case
 try:
  jobs.program=lambda _j,_e:reader_program(job,arm)
  jobs.case=lambda _j,_n,_e,_c:reader_case(job,n,arm)
  d,w=jobs.build(job,n,'A3' if arm.endswith('3') else 'B4',ctrl)
  d['start']=f'{job}-{n}-{arm}';d['batch']='dot599-reader'
  return d,w
 finally:jobs.program, jobs.case=oldp,oldc
def grid():
 for n in (2,4,8,16,32):
  for arm in ('sub3','sub4','double4','div4'):yield 'gcdguard',n,arm,'reader'
 for arm in ('sub3','sub4','double4','div4'):yield 'gcdlarge',16,arm,'reader'
 for n in (4,8,16):
  for arm in ('tuple3','tuple4','shift4','groups4'):yield 'readerones',n,arm,'reader'
 for i in (0,1,2,5,6,16):
  for arm in ('scan4','dense4','literal4','packed4'):yield 'readermember',i,arm,'reader'
 for arm in ('A3','A4','B4'):yield 'testclear',32,arm,'reader'
