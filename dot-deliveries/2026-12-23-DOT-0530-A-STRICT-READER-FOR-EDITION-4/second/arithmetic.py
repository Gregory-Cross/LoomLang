"""Independent formula obligations from E3-b, E4-b and MEMBERS."""
def bits(x):return max(1,x.bit_length())
def h(v):return bits(v[1]) if v[0]=='natural' else 1
def interval(l,u):return {'kind':'interval','lower':l,'upper':u}
def setof(*m):return {'kind':'set','members':sorted(set(m))}
def point(l,u):return {'kind':'point-interval','point':1,'lower':l,'upper':u}
def powend(p,a,m=0):return {'power':p,'plus':a,'minus':m}
def widths(S):
 if S['kind']=='set':return S['members'][0],S['members'][-1]
 return S.get('point',S['lower']),S['upper']
def deficit(S,C):
 def f(x):
  if isinstance(x,int):return max(0,x-C)
  diff=x['minus']+C-x['plus']
  if diff>=0 and diff.bit_length()>x['power']:return 0
  return {**x,'minus':x['minus']+C}
 if S['kind']=='set':return setof(*(f(v) for v in S['members']))
 l,u=f(S['lower']),f(S['upper'])
 if S['kind']=='interval' or f(S['point'])==l==0:return interval(l,u)
 return {'kind':'point-interval','point':f(S['point']),'lower':l,'upper':u}
def quote(op,vals,refs,W):
 # return exact quote information, w,c, row, width evidence S, sized-pass flag, natural result (only as mathematical test)
 if op in ('entry','literal','local','call'):return {'requested':[1,0]},1,0,'work',None,None
 if op in ('tuple','case'):
  n=len(vals);w=sum(map(h,vals))+n+1
  return {'requested':[w,n+1]},w,n+1,'pair',None,None
 if op=='length':
  t=vals[0];w=1+bits(len(t[1])) if t[0]=='tuple' else h(t)+1;c=bits(len(t[1])) if t[0]=='tuple' else 0
  return {'requested':[w,c]},w,c,'pair' if c else 'work',None,len(t[1]) if c else None
 if op=='get':
  t,i=vals
  inside=t[0]=='tuple' and i[0]=='natural' and i[1]<len(t[1])
  w=2+bits(i[1]) if inside else h(t)+h(i)+1
  return {'requested':[w,0]},w,0,'work',None,None
 a,b=map(h,vals);m=max(a,b);p=bits(2*(a+b+2));row=op+'.natural';S=None
 member={'add':'natural_add_price','sub':'natural_sub_price','compare':'b8_price'}.get(op,'e4_price')
 if any(v[0]!='natural' for v in vals):
  w=a+b+1;row=op+'.wrong-kind';member={'add':'wrong_kind_add_price','sub':'wrong_kind_sub_price','compare':'b8_price'}.get(op,'e4_price')
  return {member:dict(R=0,T=0,alpha=a+b,contributions=[a,b],gamma=1,route='wrong-kind' if op in ['add','sub','compare'] else row),'requested':[w,0]},w,0,'work',None,None
 x,y=[v[1] for v in vals];T=4*p;typ='sized';extra={};result=None
 if op=='shl' and b>=bits(W)+2:
  S=interval(powend(b-1,a),powend(b,a,1)) if a>1 else point(powend(b-1,1),powend(b,1,1))
  return {member:dict(a=a,b=b,alpha=a+b,route=row),'requested':[None,None]},None,None,'sized',S,None
 if op=='add':R=m+1;g=2*(m+1);result=x+y;S=setof(a+1) if a==b and a>=2 else setof(m,m+1)
 elif op=='sub':
  R=a;g=2*(m+1);result=max(0,x-y)
  S=interval(1,1) if a<b else interval(1,max(1,a-1)) if a==b else interval(1,a) if a==b+1 else setof(a-1,a)
 elif op=='compare':R=3;g=1+(2*m if a==b else 0);result=(x>y)-(x<y)+1;typ='pair'
 elif op=='mul':R=a+b;T=8*p;g=2*(a*b+R);result=x*y;S=setof(1,m) if min(a,b)==1 else setof(R-1,R)
 elif op=='divmod':
  extra['divisor_classification']={'classification':'positive' if y else 'zero','method':'zero-mark' if b==1 else 'validated-width','reference':refs[1]}
  if y==0:R=3;T=0;g=1;typ='pair';row='divmod.zero';result=(0,x)
  else:
   K=max(1,a-b+1);extra.update(K=K,L=min(a,b));R=a+4;result=divmod(x,y)
   if a<b:T=8*p;g=R;typ='pair';row='divmod.short'
   else:B=b+1;T=B+8*p;g=2*B+2*K*(3*B+1)+2*b+3;row='divmod.funded';S=interval(R,R) if b==1 else interval(max(5,a-b+4),R)
 elif op=='shl':
  u=(1<<b)-1;l=0 if b==1 else 1<<(b-1);R=a+u;p=bits(2*(R+2));T=4*p;g=b+1+R
  S=interval(a+l,a+u) if a>1 else interval(1,2) if b==1 else point(1+l,1+u)
  # width can be computed without materializing huge result
  result=('shift',x,y)
 elif op=='shr':
  p=bits(2*(a+2));T=4*p;result=0 if y>=a else x>>y
  if b>bits(a):R=1;g=1;S=interval(1,1);typ='far'
  else:u=(1<<b)-1;l=0 if b==1 else 1<<(b-1);R=max(1,a-l);g=b+R;S=interval(max(1,a-u),max(1,a-l))
 elif op=='and':R=min(a,b);g=R+1;result=x&y;S=setof(a) if a==b else interval(1,R)
 elif op=='or':R=m;g=R+1;result=x|y;S=setof(R)
 elif op=='xor':R=m;g=R+1;result=x^y;S=setof(m) if a!=b else interval(1,max(1,a-1))
 else:raise ValueError(op)
 w=a+b+R+T+g
 if op=='compare':c=2
 elif op=='divmod':c=3 if y==0 else 3+bits(result[0])+bits(result[1])
 elif op=='shl':c=a+y if x else 1
 else:c=bits(result)
 if op in ('add','sub'):detail=dict(R=R,T=T,left_width=a,right_width=b,m=m,p=p,work=w)
 elif op=='compare':detail=dict(R=R,T=T,a=a,b=b,m=m,p=p,alpha=a+b,gamma=g,route='natural-compare')
 else:detail=dict(R=R,T=T,a=a,b=b,p=p,alpha=a+b,gamma=g,route=row,**extra)
 q={member:detail,'requested':[w,None if typ in ['sized','far'] else c]}
 if typ=='far':q['header_size']={'basis':'headers','construction':1,'size_pass':'unreached'}
 return q,w,c,typ,S,result

def ranges(op,vals,refs,c,stage,result):
 a,b=map(h,vals);x,y=[v[1] for v in vals];r=[]
 def put(i,f,l,s):r.append(dict(position=i,first=f,last=l,sweep=s,reference=refs[i-1]))
 if op in ('add','sub','mul'):
  for i,v in enumerate((a,b),1):put(i,0,min(v,c)-1 if stage and op=='mul' else v-1,'column')
 elif op=='divmod':
  if y==0:return []
  if a<b:
   if stage:put(1,a-1,0,'remainder-emission')
  else:
   put(1,a-1,0,'dividend');put(2,b-1,0,'compare')
   if result[0]>0:put(2,0,b-1,'subtract')
 elif op=='shl':
  if stage:
   if x:put(1,0,a-1,'copy')
  else:
   put(2,b-1,0,'amount')
   if a==1:put(1,0,0,'zero-test')
 elif op=='shr':
  if stage:
   if y<a:put(1,y,a-1,'copy')
  elif b<=bits(a):put(2,b-1,0,'amount')
 elif op in ('and','or','xor'):
  t=min(a,b) if op=='and' else max(a,b)
  for i,v in enumerate((a,b),1):
   if stage:put(i,0,min(c,v)-1,'column')
   elif min(t,v)>=c:put(i,min(t,v)-1,c-1,'column')
 elif op=='compare' and a==b:
  d=bits(x^y)-1 if x!=y else 0
  for i in (1,2):put(i,a-1,d,'compare')
 return r
