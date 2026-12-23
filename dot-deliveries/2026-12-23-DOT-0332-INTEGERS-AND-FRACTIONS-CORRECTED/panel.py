"""Independent mathematical oracle and frozen shape bank; no model result is accepted as oracle."""
from library import *
from fractions import Fraction
from math import gcd
import random,hashlib,sys
sys.setrecursionlimit(18000)
D=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def isint(v):return isinstance(v,Case) and v.ch=='zrow' and v.j in (0,1) and type(v.v)==int and v.v>=0
def isnat(v):return type(v)==int and v>=0
def frac(n,d=1):
 f=Fraction(n,d);return (z(f.numerator),f.denominator)
def qval(x):return Fraction(unz(x[0]),x[1])
def ok(v):return Case('qout',0,v)
def err(k):return Case('qout',k,())
def status(p,raw=False):
 if type(p)!=tuple or len(p)!=2 or not isint(p[0]) or not isnat(p[1]):return 2
 if p[1]==0:return 1
 return 0 if raw or gcd(abs(unz(p[0])),p[1])==1 else 2
def idiv(a,b):
 if b==0:return (0,a)
 r=a%abs(b);return ((a-r)//b,r)
def bezout(n,d):
 a,b=abs(n),d;x,y=1,0;u,v=0,1
 while b:
  k,r=divmod(a,b);a,b=b,r;x,y=y,x-k*y;u,v=v,u-k*v
 assert a==1
 return (x if n>=0 else -x,u)
def oracle(kind,cmd):
 ops=IOPS if kind=='integer' else FOPS;ch='zcmd' if kind=='integer' else 'qcmd'
 if not isinstance(cmd,Case) or cmd.ch!=ch or not (0<=cmd.j<len(ops)):return NONE
 op=ops[cmd.j];n=arity(kind,op);payload=cmd.v
 if n==1:xs=[payload]
 elif type(payload)!=tuple or len(payload)!=n:return 0 if op in ('check','checkadd','checkmul') else NONE if kind=='integer' else err(2)
 else:xs=list(payload)
 if kind=='integer':
  if op=='fromnat':return z(xs[0]) if isnat(xs[0]) else NONE
  if not all(isint(v) for v in xs):return 0 if op=='check' else NONE
  a,*r=map(unz,xs)
  if op=='neg':return z(-a)
  if op=='size':return abs(a)
  b=r[0]
  if op=='add':return z(a+b)
  if op=='sub':return z(a-b)
  if op=='mul':return z(a*b)
  if op=='cmp':return Case('order',0 if a<b else 2 if a>b else 1,())
  if op=='div':return tuple(map(z,idiv(a,b)))
  if op=='check':return int(tuple(r[1:])==idiv(a,b))
  raise ValueError(op)
 if op=='fromint':return ok((xs[0],1)) if isint(xs[0]) else err(2)
 if op=='read':
  st=status(xs[0],True);return err(st) if st else ok(frac(qval(xs[0])))
 if op=='gcd':return gcd(*xs) if all(isnat(v) for v in xs) else err(2)
 if op in ('harmeach','harmfinal'):
  return ok(frac(sum((Fraction(1,k) for k in range(1,xs[0]+1)),Fraction()))) if isnat(xs[0]) else err(2)
 if op in ('checkadd','checkmul'):
  a,b,c,u,v=xs
  if status(a) or status(b) or status(c,True) or not isint(u) or not isint(v):return 0
  relation=qval(a)+qval(b) if op=='checkadd' else qval(a)*qval(b)
  return int(relation==qval(c) and unz(u)*unz(c[0])+unz(v)*c[1]==1)
 st=next((status(v) for v in xs if status(v)),0)
 if st:return err(st)
 a,*r=map(qval,xs)
 if op=='neg':return ok(frac(-a))
 if op=='inv':return ok(frac(1/a)) if a else err(1)
 b=r[0]
 if op=='cmp':return ok(Case('order',0 if a<b else 2 if a>b else 1,()))
 if op=='add':return ok(frac(a+b))
 if op=='sub':return ok(frac(a-b))
 if op=='mul':return ok(frac(a*b))
 if op=='div':return ok(frac(a/b)) if b else err(1)
 if op=='solve':
  b,c,d,e,f=r;det=a*d-b*c
  if not det:return err(3)
  x=(e*d-b*f)/det;y=(a*f-e*c)/det
  assert a*x+b*y==e and c*x+d*y==f
  return ok((frac(x),frac(y),1))
 raise ValueError(op)
def right_args(kind,op,rng,i):
 def iz():return rng.randint(-12,12)
 def qsmall():return frac(rng.randint(-5,5),rng.randint(1,6))
 if kind=='integer':
  if op=='fromnat':return [rng.randint(0,200)]
  a,b=iz(),iz()
  if op in ('neg','size'):return [z(a)]
  if op=='check':q,r=idiv(a,b);return list(map(z,(a,b,q,r)))
  return [z(a),z(b)]
 if op=='fromint':return [z(iz())]
 if op=='read':return [(z(iz()),rng.randint(1,12))]
 if op in ('neg','inv'):return [qsmall()]
 if op=='gcd':return [rng.randint(0,100),rng.randint(0,100)]
 if op in ('harmeach','harmfinal'):return [i%4]
 if op=='solve':
  # small exact systems, some singular. Good operand shapes either way.
  return [frac(rng.randint(-2,2),rng.randint(1,3)) for _ in range(6)]
 a,b=qsmall(),qsmall()
 if op in ('checkadd','checkmul'):
  c=frac(qval(a)+qval(b) if op=='checkadd' else qval(a)*qval(b))
  u,v=bezout(unz(c[0]),c[1]);return [a,b,c,z(u),z(v)]
 return [a,b]
def bad_integer(i):
 n=i%37
 return [n,(),(n,),Case('order',i%3,()),Case('option',0,()),Case('truth',i%2,()),Case('zrow',0,(n,)),Case('zrow',1,Case('option',0,())),Case('zrow',0,Case('zrow',1,n)),Case('zrow',1,(n,n+1))][(i//7)%10]
def bad_natural(i):
 n=i%37
 return [(),(n,),z(-n-1),z(n),Case('order',i%3,()),Case('option',0,()),Case('truth',i%2,()),(z(n),n),Case('zrow',0,(n,)),((n,),)][(i//7)%10]
def bad_frac(i,allow_unreduced):
 n=i%37
 values=[n,z(n),(),(z(n),),(z(n),1,n),(n,1),(Case('zrow',0,(n,)),1),(z(n),z(1)),(z(n),0)]
 if allow_unreduced:values.append((z(2*(n+1)),2))
 return values[(i//5)%len(values)]
def bad_arg(kind,op,pos,i):
 if kind=='integer':return bad_natural(i) if op=='fromnat' else bad_integer(i)
 if op=='fromint' or (op in ('checkadd','checkmul') and pos>=3):return bad_integer(i)
 if op in ('gcd','harmeach','harmfinal'):return bad_natural(i)
 return bad_frac(i,allow_unreduced=op!='read' and not (op in ('checkadd','checkmul') and pos==2))
def payload(kind,op,xs):return xs[0] if arity(kind,op)==1 else tuple(xs)
def bank():
 rng=random.Random(33220261223)
 for kind,ops in [('integer',IOPS),('fraction',FOPS)]:
  slots=[(op,j) for op in ops for j in range(arity(kind,op))]
  for i in range(1000):
   op,pos=slots[i%len(slots)]; xs=right_args(kind,op,rng,i)
   xs[pos]=bad_arg(kind,op,pos,i)
   yield kind,'wrong',op,pos,command(kind,op,payload(kind,op,xs)),f'{kind}-W{i:04}'
  multi=[op for op in ops if arity(kind,op)>1]
  for i in range(100):
   op=multi[i%len(multi)];xs=right_args(kind,op,rng,i);mode=(i//len(multi))%4
   if mode==0:cmd=command(kind,op,tuple(xs+[z(i)]))
   elif mode==1:cmd=command(kind,op,tuple(xs[:-1]))
   elif mode==2:cmd=command(kind,op,z(i))
   else:cmd=Case('truth',i%2,tuple(xs))
   yield kind,'envelope',op,mode,cmd,f'{kind}-E{i:04}'
  for i in range(1000):
   op=ops[i%len(ops)];xs=right_args(kind,op,rng,i)
   yield kind,'right',op,None,command(kind,op,payload(kind,op,xs)),f'{kind}-R{i:04}'
 # Hand prices, frozen independent totals already in HAND-PRICES.md
 rows=[('integer','fromnat',0,63,6),('integer','neg',z(0),92,8),('integer','size',z(-1),88,5),
       ('integer','cmp',(z(0),z(-1)),193,16),('integer','mul',(z(0),z(3)),221,18),
       ('integer','mul',(z(2),z(3)),647,54),('fraction','fromint',z(0),74,9),
       ('fraction','fromint',0,36,4),('fraction','gcd',(0,0),219,16),('fraction','read',(z(0),2),306,25)]
 for i,(kind,op,p,w,c) in enumerate(rows,1):
  yield kind,'hand',op,(w,c),command(kind,op,p),f'H{i:02}'
 # Selected native wider products, both orientations, sign and zero.
 for kind in ('integer','fraction'):
  for i,(a,b) in enumerate([(3,2**127),(2**127,3),(-3,2**127),(2**127,-3),(3,2**31),(2**31,3),(2**16-1,2**16-1),(0,2**127)]):
   p=(z(a),z(b)) if kind=='integer' else (frac(a),frac(b))
   yield kind,'skew','mul',None,command(kind,'mul',p),f'{kind}-P{i:02}'
def main():
 docs={k:graph(k,'F') for k in ('integer','fraction')}
 # Freeze bank command bytes and independent expected results *before* model/native.
 rows=[]
 for kind,cohort,op,pos,cmd,key in bank():
  expected=oracle(kind,cmd)
  rows.append(dict(kind=kind,cohort=cohort,op=op,position=pos,key=key,cmd=pack(cmd),expected=pack(expected)))
 raw=b''.join(encode(r) for r in rows);(D/'bank.jsonl').write_bytes(raw)
 print('bank',len(rows),sha(raw))
 pred=[];mismatches=[]
 for row in rows:
  kind=row['kind'];cmd=unpack(row['cmd']);expected=unpack(row['expected'])
  try:v,m=model(docs[kind],cmd)
  except (AssertionError,RuntimeError,TypeError,KeyError,ValueError) as ex:
   mismatches.append(dict(key=row['key'],issue=type(ex).__name__+':'+str(ex)));continue
  if v!=expected:
   mismatches.append(dict(key=row['key'],actual=pack(v),expected=row['expected']));continue
  hand_equal=(m.W,m.C)==tuple(row['position']) if row['cohort']=='hand' else None
  raw=encode(make_start(docs[kind],cmd,m.W,m.C,row['key'],kind))
  pred.append(dict(row,W=m.W,C=m.C,E=m.E,shown=display(v) if type(v)!=int else v,bytes=len(raw),sha256=sha(raw),hand_equal=hand_equal))
 (D/'predictions.jsonl').write_bytes(b''.join(encode(r) for r in pred))
 (D/'model-mismatches.json').write_text(json.dumps(mismatches,indent=2)+'\n')
 print('model',len(pred), 'mismatch',len(mismatches),'hand',[(r['key'],r['W'],r['C'],r['hand_equal']) for r in pred if r['cohort']=='hand'])
if __name__=='__main__':main()
