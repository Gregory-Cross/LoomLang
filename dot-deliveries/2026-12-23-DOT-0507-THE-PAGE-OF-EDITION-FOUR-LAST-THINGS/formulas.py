import json,pathlib,random,collections,re,math,sys
p=pathlib.Path(__file__).resolve().parent
d=json.load(open(p/'page/descriptor.json'));base=json.load(open(p.parent/'inputs/compiler/m2/editions/E3/descriptor.json'))
def bits(x):return max(1,x.bit_length())
def norm(s):
 s=s.replace('−','-').replace('^','**') if False else s.replace('−','-')
 s=re.sub(r'(?<![<>=!])=(?!=)','==',s);s=s.replace('a==b>=2','a==b and b>=2').replace('4p','4*p').replace('2m','2*m').replace('2(m+1)','2*(m+1)')
 return s
codes={}
def ev(s,e):
 if s not in codes:codes[s]=compile(norm(s),'<bound formula>','eval')
 return eval(codes[s],{'__builtins__':{},'bits':bits,'min':min,'max':max,'h':lambda n:bits(n) if type(n)==int else 1},e)
def env(x,y):
 a,b=bits(x),bits(y);m=max(a,b);return dict(x=x,y=y,a=a,b=b,m=m,u=(1<<b)-1,l=0 if b==1 else 1<<(b-1),B=b+1,K=max(1,a-b+1),L=min(a,b),p=bits(2*(a+b+2)))
def words(row,e):
 x,y,a,b,m,u,l,B,K,L=(e[k] for k in 'x y a b m u l B K L'.split())
 pp=bits(2*(a+b+2))
 if row=='mul.natural':r=a+b;t=8*pp;g=2*(a*b+r);c=bits(x*y)
 elif row=='divmod.zero':r=3;t=0;g=1;c=3
 elif row=='divmod.short':r=a+4;t=8*pp;g=2*r;c=a+4
 elif row=='divmod.funded':r=a+4;t=B+8*pp;g=2*B+2*K*(3*B+1)+2*b+3;q,rem=divmod(x,y);c=3+bits(q)+bits(rem)
 elif row=='shl.natural':r=a+u;pp=bits(2*(r+2));t=4*pp;g=b+1+r;c=a+y if x else 1
 elif row=='shr.natural':r=max(1,a-l) if b<=bits(a) else 1;pp=bits(2*(a+2));t=4*pp;g=(b if b<=bits(a) else 0)+r;c=max(1,a-y)
 else:
  op=row.split('.')[0];r=min(a,b) if op=='and' else m;t=4*pp;g=r+1;c=bits({'and':x&y,'or':x|y,'xor':x^y}[op])
 return dict(R=r,p=pp,T=t,gamma=g,c=c,work=a+b+r+t+g)
def wordS(row,e):
 a,b,m,l,u,R=(e.get(k) for k in 'a b m l u R'.split())
 if row=='add.natural':return ('set',a+1) if a==b>=2 else ('set',m,m+1)
 if row=='sub.natural':
  return ('interval',1,1) if a<b else ('interval',1,max(1,a-1)) if a==b else ('interval',1,a) if a==b+1 else ('set',a-1,a)
 if row=='mul.natural':return ('set',1,m) if min(a,b)==1 else ('set',a+b-1,a+b)
 if row=='divmod.funded':return ('interval',a+4,a+4) if b==1 else ('interval',5,R)
 if row=='shl.natural':return ('interval',a+l,a+u) if a>=2 else ('interval',1,2) if b==1 else ('point-interval',1,1+l,1+u)
 if row=='shr.natural':return ('interval',max(1,a-u),max(1,a-l)) if b<=bits(a) else ('interval',1,1)
 if row=='and.natural':return ('set',a) if a==b else ('interval',1,min(a,b))
 if row=='or.natural':return ('set',m)
 if row=='xor.natural':return ('set',m) if a!=b else ('interval',1,max(1,a-1))
cnt=collections.Counter();diff=[];errors=collections.Counter();rng=random.Random(507)
def check(k,z,w,e):
 cnt[k]+=1
 if z!=w:errors[k]+=1
 if z!=w and len(diff)<100:diff.append(dict(field=k,descriptor=str(z),words=str(w),a=e.get('a'),b=e.get('b')))
def test(x,y):
 e=env(x,y);div='divmod.zero' if y==0 else 'divmod.short' if e['a']<e['b'] else 'divmod.funded'
 for row in ['mul.natural',div,'shl.natural','shr.natural','and.natural','or.natural','xor.natural']:
  v=e.copy();w=words(row,v);rr=d['rows'][row]
  for k in ('R','p','T','gamma','c','work'):
   try:v[k]=ev(rr[k],v);check(row+'.'+k,v[k],w[k],v)
   except Exception as exc:errors[row+'.'+k+': '+type(exc).__name__]+=1
  for k in ('certified','size_from_headers'):
   if k in rr:
    v['W']=rng.randrange(0,1000)
    check(row+'.'+k,ev(rr[k],v), v['b']>=bits(v['W'])+2 if k=='certified' else v['b']>bits(v['a']),v)
  if row in d['widths']['S']:
   for cond,kind,*ends in d['widths']['S'][row]:
    if cond in ('always','else') or ev(cond,v):
     check(row+'.S',(kind,*[ev(z,v) for z in ends]),wordS(row,v),v);break
 for row in ('add.natural','sub.natural'):
  v=e.copy();ww=wordS(row,v)
  for cond,kind,*ends in d['widths']['S'][row]:
   if cond in ('always','else') or ev(cond,v):
    check(row+'.S',(kind,*[ev(z,v) for z in ends]),ww,v);break
  f=base['rows'][row]['price'];a,b,m,pp=(e[k] for k in ('a','b','m','p'))
  rw=(a+b+3*(m+1)+4*pp,bits(x+y)) if row=='add.natural' else (a+b+a+4*pp+2*(m+1),bits(max(x-y,0)))
  check(row+'.base-price',tuple(ev(z,v) for z in f),rw,e)
 row='compare.same-width' if e['a']==e['b'] else 'compare.different-width';a,b,m,pp=(e[k] for k in ('a','b','m','p'))
 check(row+'.base-price',tuple(ev(z,e) for z in base['rows'][row]['price']),(a+b+4+4*pp+(2*m if a==b else 0),2),e)
for x in range(256):
 for y in range(256):test(x,y)
for _ in range(1000):
 a,b=rng.randrange(9,257),rng.randrange(9,257)
 test((1<<(a-1))|rng.getrandbits(a-1),(1<<(b-1))|rng.getrandbits(b-1))
for row,rr in d['rows'].items():
 if row.endswith('wrong-kind'):
  for x,y in [(('tuple',),0),(0,('case',)),(('tuple',),('case',)),(('case',),2**255)]:
   e={'x':x,'y':y};check(row+'.work',ev(rr['work'],e),1+(bits(x) if type(x)is int else 1)+(bits(y) if type(y)is int else 1),e);check(row+'.c',ev(rr['c'],e),0,e)
out={'counts':dict(cnt),'differences_first100':diff,'errors':dict(errors),'total':sum(cnt.values())}
(p/'FORMULAS.json').write_text(json.dumps(out,indent=2)+'\n');print(out['total'],len(diff),out['errors'])
