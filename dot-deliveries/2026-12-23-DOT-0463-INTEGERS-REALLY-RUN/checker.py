"""Independent Python integer and event-tariff checks on exact captured records."""
import math,json
def bits(n):return max(1,n.bit_length())
def signed(n,mode):
 if mode=='rows':return f'Integer.{int(n<0)}({n if n>=0 else -n-1})'
 return tup(int(n<0),abs(n))
def tup(*a):return '⟨'+','.join(map(str,a))+'⟩'
def expected(a,b,mode):
 def s(x):return signed(x,mode)
 if b:
  q,r=divmod(a,abs(b));q*=1 if b>0 else -1
 else:q,r=0,a
 g=math.gcd(a,b)
 return (abs(a),s(-a),int(a>b)-int(a<b)+1,s(a+b),s(a-b),s(a*b),tup(s(q),s(r)),tup(s(g),s(a//g if g else 0),s(b//g if g else 0)),s(abs(a)-abs(b)))
def key(x):return json.dumps(x,separators=(',',':'))
def check_records(doc,out,expected_result):
 events=0;structs=0;tot=[0,0];vals={};price_fail=[];last=None
 def read(ref):return vals[key(ref)]
 def put(ref,value):vals[key(ref)]=value
 def vpool(r):
  d=doc['pool'][r]
  if isinstance(d,int): return d
  if d[0]=='case': return ('case',d[1],d[3],vpool(d[4]))
  if d[0]=='tuple':return tuple(vpool(x) for x in d[1])
  raise ValueError(d)
 for r in doc['pool']:put(r,vpool(r))
 put(['canonical','natural-zero'],0);put(['builtin','empty-tuple'],());put(['builtin','none'],('case','option',0,()))
 def contrib(x):return bits(x)if isinstance(x,int)else 1
 for l in out.splitlines():
  x=json.loads(l);last=x
  if x['kind']=='private-structure':structs+=1;continue
  if x['kind']!='private-event':continue
  events+=1
  ev=x['event'];q=x['fragments'][0];stage=next((f for f in x['fragments']if f['phase']=='Stage'),None)
  if stage is None: return dict(ok=False,why='no Stage',events=events,final=last)
  operands=[read(i['reference'])for i in x['source'].get('operands',[])]
  if ev in ('entry','literal','local','call'):p=(1,0)
  elif ev in ('case','tuple'):
   h=sum(contrib(o)for o in operands);j=len(operands);p=(h+j+1,j+1)
   if ev=='case':put(stage['reference'],('case',x['source']['choice'],x['source']['alternative'],operands[0]))
   else:put(stage['reference'],tuple(operands))
  elif ev=='get':
   z,i=operands;p=(contrib(z)+contrib(i)+1,0);assert isinstance(i,int) and i<len(z) and not (z and z[0]=='case');assert read(stage['reference'])==z[i]
  elif ev in ('add','sub','compare','mul','xor','divmod'):
   a,b=operands;assert isinstance(a,int)and isinstance(b,int)
   aw,bw=bits(a),bits(b);m=max(aw,bw);h=bits(2*(aw+bw+2))
   if ev=='add':r=a+b;p=(aw+bw+3*(m+1)+4*h,bits(r))
   if ev=='sub':r=max(a-b,0);p=(aw+bw+aw+4*h+2*(m+1),bits(r))
   if ev=='compare':r=('case','order',1+int(a>b)-int(a<b),());p=(aw+bw+4+4*h+2*aw*(aw==bw),2)
   if ev=='mul':r=a*b;p=(aw+bw+aw+bw+8*h+2*(aw*bw+aw+bw),bits(r))
   if ev=='xor':r=a^b;p=(aw+bw+m+4*h+m+1,bits(r))
   if ev=='divmod':
    r=divmod(a,b)if b else (0,a)
    if not b:p=(aw+bw+4,3)
    elif aw<bw:p=(aw+bw+3*(aw+4)+8*h,aw+4)
    else:
     B=bw+1;K=aw-bw+1;N=6*K*B+2*K+4*B+1
     p=(2*(aw+bw)+5+8*h+N,3+bits(r[0])+bits(r[1]))
    for ns in stage.get('natural_stages',[]):
     i=0 if ns['role']=='quotient' else 1;assert ns['natural']==r[i];put(ns['reference'],r[i])
    assert tuple(read(s)for s in stage['slots'])==r
   elif ev=='compare':assert stage['header']['alternative']==r[2]
   else:assert stage['natural']==r
   put(stage['reference'],r)
  else:raise ValueError(ev)
  got=x['event_debit']
  if tuple(got)!=p:price_fail.append([ev,p,got])
  tot=[tot[i]+p[i]for i in (0,1)]
  if tuple(tot)!=tuple(x['committed_pair']):price_fail.append(['cumulative',tot,x['committed_pair']])
 result=last.get('projection',{}).get('result')
 return dict(ok=str(result)==str(expected_result) and not price_fail,got=result,events=events,structures=structs,price=tot,price_fail=price_fail[:3],price_fail_count=len(price_fail))
