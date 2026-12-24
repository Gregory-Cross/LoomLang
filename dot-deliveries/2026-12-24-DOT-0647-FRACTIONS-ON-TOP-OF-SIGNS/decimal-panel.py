from fractions import Fraction as F
import sys,pathlib,json,hashlib
from fraction_gen import Q,D,start,signed
from fraccost import wholeprice
W=pathlib.Path(sys.argv[2]);rows=[]
def frac(f):return ('tuple',signed(f.numerator),f.denominator)
def si(n):return 'signed.'+str(int(n<0))+'('+str(abs(n))+')'
def sf(f):return f'⟨{si(f.numerator)},{f.denominator}⟩'
def add(op,a,b,w,k):
 if op=='fromTwo':
  result=F(a,b);expect='option.1('+sf(result)+')'
  data=('tuple',signed(a),signed(b))
 elif op=='wholeRest':
  q=a.numerator//a.denominator;expect=f'⟨{si(q)},{sf(a-q)}⟩';data=frac(a)
 else:
  result={'fracAdd':lambda:a+b,'fracSub':lambda:a-b,'fracMul':lambda:a*b,'fracDiv':lambda:a/b,'fracCmp':lambda:(a>b)+(a>=b)}[op]()
  expect=f'order.{result}(⟨⟩)'if op=='fracCmp'else 'option.1('+sf(result)+')'if op=='fracDiv'else sf(result)
  data=('tuple',frac(a),frac(b))
 p=json.loads((D/('program-'+op+'.json')).read_text());name=f'decimal-{w}-{op}-{k}';doc=start(p,name,data)
 q=wholeprice(op,F(a),F(b));doc['grant']={'W':q[0],'C':q[1]}
 raw=(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n').encode();(W/'starts'/(name+'.json')).write_bytes(raw)
 rows.append(dict(name=name,op=op,x=str(a),y=str(b),width=w,group='decimal',price=q,expected=expect,start_sha=hashlib.sha256(raw).hexdigest(),observers=['ordinary']))
for w in (1,10,100):
 h=10**w-1;l=10**(w-1)
 a=F(h,h-1);b=F(-(h-2),h-1);c=F(l+1,l)
 for i,(u,v)in enumerate([(h,h-1),(-h,h),(h,-l)]):add('fromTwo',u,v,w,i)
 for op in ('fracAdd','fracSub','fracMul','fracDiv','fracCmp'):
  for i,(u,v)in enumerate([(a,a),(a,b),(b,c)]):add(op,u,v,w,i)
 for i,u in enumerate((a,b,c)):add('wholeRest',u,F(0),w,i)
(D/'PLAN-decimal.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n');(W/'PLAN.json').write_text(json.dumps(rows))
print(len(rows),'decimal exact grant offers')
