"""Independent mathematical predictions using ordinary Python integer values."""
import random,json,sys
r=random.Random(63020261224)
values=sorted({0,1,2,9,10,999,1000,123456789,999999999,1000000000,
 *[2**i+j for i in (8,16,32,64,96,128) for j in (-1,0,1)],
 *[r.getrandbits(r.randint(1,128)) for _ in range(48)]})
rows=[]
def add(op,args,expect):rows.append({'op':op,'args':[str(v) for v in args],'expect':str(expect)})
for a in values:
 add('roundtrip',[a],a)
 add('copy',[a],a)
 add('pred',[a],a-1 if a else 'NO_PREDECESSOR')
 add('width',[a],max(1,a.bit_length()))
 add('zero',[a],int(a==0))
for a in values:
 for b in (a,values[r.randrange(len(values))]):
  add('equal',[a,b],int(a==b));add('compare',[a,b],(a>b)-(a<b))
# Price recurrence from exact based E3 arithmetic table, modest positive widths only.
for a in (1,2,3,7,8,16,31,32,33,64,65,127,128,129,256):
 for b in (1,a,max(1,a-1),min(256,a+1)):
  for name in ('quote-add','quote-sub'):
   m=max(a,b);p=(2*(a+b+2)).bit_length();reserve=m+1 if name=='quote-add' else a
   add(name,[a,b],a+b+reserve+2*(m+1)+4*p)
print(json.dumps({'seed':63020261224,'rows':rows},separators=(',',':')))
