# PROPOSED logical quote alternatives: conservative sign-aware schedule;
# no host-time mapping. Source natural rows E3/E4 draft.
def bits(x):return max(1,x.bit_length())
def aw(a,b):return a+b+3*(max(a,b)+1)+4*bits(2*(a+b+2))
def sw(a,b):return a+b+a+4*bits(2*(a+b+2))+2*(max(a,b)+1)
def kw(a,b):return a+b+4+4*bits(2*(a+b+2))+2*max(a,b) # reserve equal-width branch
def mw(a,b):return 4*(a+b)+8*bits(2*(a+b+2))+2*a*b
def dw(a,b):
 # Upper bound over divisor actual widths b'≤b and input actual a'≤a.
 # R=a+4, B=b+1, L=max(1,a); all coefficients positive.
 R=a+4;B=b+1;p=bits(2*(a+b+2))
 return max(a+b+3*R+8*p,a+b+R+3*B+8*p+2*a*(3*B+1)+2*b+3)
def quote(x,y,op):
 a,b=bits(x if x>=0 else -x-1),bits(y if y>=0 else -y-1);m=max(a,b);A=a+int(x<0);B=b+int(y<0)
 if op=='add':
  if x>=0 and y>=0:return 6+aw(a,b)
  if x<0 and y<0:return 6+aw(a,b)+aw(m+1,1)
  return 6+kw(a,b)+max(sw(a,b),sw(b,a))+sw(m,1)
 if op=='mul':
  return 8+int(x<0)*aw(a,1)+int(y<0)*aw(b,1)+mw(A,B)+int((x<0)!=(y<0))*sw(A+B,1)
 if op=='div':
  if y==0:return 6+a+b
  # directly divide offset payload, no negative-dividend conversion.
  # quotient and remainder corrections depend on sign, reserve by widths.
  return 10+int(y<0)*aw(b,1)+dw(a,B)+int(x<0 and y<0)*aw(a,1)+int(x>=0 and y<0)*(kw(a,1)+sw(a,1))+int(x<0)*(sw(B,1)+sw(B,B))
 raise ValueError(op)
if __name__=='__main__':
 import json
 from panel import deserialize,fromz
 for r in map(json.loads,open('../model.jsonl')):
  if r['group'] not in ('w4','w16','w64','w128')or r['op'] not in ('add','mul','div'):continue
  x,y=map(fromz,deserialize(r['args']))
  print(json.dumps(dict(op=r['op'],a=x,b=y,library=r['new']['W'],proposed_quote=quote(x,y,r['op']))))
