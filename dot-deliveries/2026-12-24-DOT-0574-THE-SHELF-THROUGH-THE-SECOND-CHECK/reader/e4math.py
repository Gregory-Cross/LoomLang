"""E4 page-derived prices, witnesses and values (no evaluator imports)."""
from machine0553 import bits,width,NONE,Unknown
OPS=set('MUL DIVMOD SHL SHR AND OR XOR'.split())
def quote(op,vs,W,C):
 name=op.lower()
 if not all(type(x)==int for x in vs):
  h=list(map(width,vs));return dict(price=(sum(h)+1,0),row=name+'.wrong-kind',q=dict(route=name+'.wrong-kind',contributions=h,alpha=sum(h),R=0,T=0,gamma=1),v=NONE,mode='work')
 x,y=vs;a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2));route=name+'.natural';mode='sized';far=False;cert=False;K=None
 if op=='MUL':
  R=a+b;T=R+8*p;gamma=a*b+2*R;v=x*y;c=bits(v);S=('set',sorted(set([1,m] if min(a,b)==1 else [R-1,R])))
 elif op=='DIVMOD':
  if y==0:
   R=3;T=0;gamma=1;c=3;v=('t',(0,x));route='divmod.zero';mode='pair';S=None
  else:
   q,r=divmod(x,y);v=('t',(q,r));R=a+4;K=max(1,a-b+1);B=b+1;c=3+bits(q)+bits(r)
   if a<b:T=8*p;gamma=R;route='divmod.short';mode='pair';S=None
   else:T=B+K+8*p;gamma=B+K*(B+1)+b+R;route='divmod.funded';S=('interval',[R if b==1 else max(5,a-b+4),R])
 elif op=='SHL':
  if x==0:R=1;p=bits(2*(R+2));T=4*p;gamma=1;c=1;v=0;route='shl.zero';mode='pair';S=None
  else:
   c=a+y;cert=b>=bits(W)+2
   if cert:
    return dict(price=(W+1,c),row='shl.natural',q=dict(a=a,b=b,alpha=a+b,route='shl.natural'),v=None,mode='sized',cert=True,S=('power',[dict(minus=0,plus=a,power=b-1),dict(minus=1,plus=a,power=b)]))
   u=2**b-1;l=0 if b==1 else 2**(b-1);R=a+u;p=bits(2*(R+2));T=4*p;gamma=b+R;S=('interval',[a+l,a+u])
   w=a+b+R+T+gamma
   if w<=W and c<=C and c>100000:raise Unknown('bounded shift formation')
   v=x<<y if w<=W and c<=C else None
 elif op=='SHR':
  p=bits(2*(a+2));T=4*p;far=b>bits(a)
  if far:R=1;gamma=1;c=1;v=0;S=('interval',[1,1])
  else:
   l=0 if b==1 else 2**(b-1);u=2**b-1;R=max(1,a-l);gamma=b+R;c=max(1,a-y);v=x>>y if y<a else 0;S=('interval',[max(1,a-u),max(1,a-l)])
 else:
  R=min(a,b) if op=='AND' else m;T=4*p;gamma=R+1
  v=x&y if op=='AND' else x|y if op=='OR' else x^y;c=bits(v)
  S=('set',[a]) if op=='AND' and a==b else ('interval',[1,R]) if op=='AND' else ('set',[m]) if op=='OR' or a!=b else ('interval',[1,max(1,a-1)])
 q=dict(a=a,b=b,alpha=a+b,R=R,T=T,gamma=gamma,p=p,route=route)
 if K is not None:q['K']=K
 return dict(price=(a+b+R+T+gamma,c),row=route,q=q,v=v,mode=mode,far=far,cert=cert,S=S)
def rng(j,ref,a,b,sweep):return dict(position=j,reference=ref,first=a,last=b,sweep=sweep)
def ranges(op,vs,refs,c,info,stage=False):
 a,b=map(bits,vs);x,y=vs
 rr=lambda j,s,t,w:rng(j,refs[j-1],s,t,w)
 if op in ('ADD','SUB'):return [rr(1,0,a-1,'column'),rr(2,0,b-1,'column')]
 if op=='MUL':return [] if stage else [rr(1,0,a-1,'column'),rr(2,0,b-1,'column')]
 if op=='DIVMOD':
  if info['row']=='divmod.zero':return []
  if info['row']=='divmod.short':return [rr(1,a-1,0,'remainder-emission')] if stage else []
  return [] if stage else [rr(1,a-1,0,'dividend'),rr(2,0,b-1,'divisor')]
 if op=='SHL':
  if x==0:return []
  return [rr(1,0,a-1,'copy')] if stage else [rr(2,b-1,0,'amount')]
 if op=='SHR':
  if stage:return [rr(1,y,a-1,'copy')] if y<a else []
  return [] if info.get('far') else [rr(2,b-1,0,'amount')]
 t=min(a,b) if op=='AND' else max(a,b)
 return [rr(j,0,min(c,v)-1,'column') for j,v in enumerate([a,b],1)] if stage else [rr(j,min(t,v)-1,c-1,'column') for j,v in enumerate([a,b],1) if min(t,v)>=c]
def evidence(info,C,refs,location,visit,profile):
 kind,S=info['S'];row=info['row'];op=row.split('.')[0];expr={'mul':'bits(left*right)','divmod':'3+bits(quotient)+bits(remainder)','shl':'bits(left<<right)','shr':'bits(left>>right)','and':'bits(left&right)','or':'bits(left|right)','xor':'bits(left^right)'}[op]
 if kind=='power':
  D=[]
  for z in S:
   minus=z['minus']+C;power=z['power'];plus=z['plus'];delta=minus-plus
   zero=delta>=0 and bits(delta)>power
   D.append(0 if zero else dict(z,minus=minus))
  form=lambda v:dict(kind='interval',lower=v[0],upper=v[-1])
  exactS=None;exactD=0 if D==[0,0] else None;minimum=D[0];classification='sufficient' if D==[0,0] else 'undetermined' if D[0]==0 else 'short'
 else:
  D=sorted(set(max(0,s-C) for s in S));form=lambda v:dict(kind='set',members=v) if kind=='set' else dict(kind='interval',lower=v[0],upper=v[-1]);exactS=S[0] if S[0]==S[-1] else None;exactD=D[0] if D[0]==D[-1] else None;minimum=D[0];classification='sufficient' if D[-1]==0 else 'short' if D[0]>0 else 'undetermined'
 return dict(classification=classification,minimum=minimum,exact_width=exactS,exact_deficit=exactD,possible_widths=form(S),deficit_image=form(D),symbolic_deficit=dict(**location,visit=visit,C=C,operands=refs,profile=profile,price_row=row,expression='max(0,'+expr+'-C)'))
