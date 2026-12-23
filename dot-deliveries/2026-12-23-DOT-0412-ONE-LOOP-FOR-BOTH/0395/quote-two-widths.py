"""PROPOSED width-only magnitude divmod reserve: exact row for possible widths, max finite set."""
def bits(x):return max(1,x.bit_length())
def D(a,b):
 p=bits(2*(a+b+2));R=a+4;B=b+1
 return a+b+3*R+8*p if a<b else a+b+R+3*B+8*p+2*(a-b+1)*(3*B+1)+2*b+3
def reserve(a,b,negative_divisor):
 return max(D(a,b),D(a,b+1)) if negative_divisor else D(a,b)
if __name__=='__main__':
 import random,json
 rng=random.Random(412);cases=0
 for a in range(1,129):
  for b in range(1,129):
   for z in (0,1):
    u=rng.randrange(1<<(a-1),1<<a)
    for v in (1<<(b-1),(1<<b)-1):
     mag=v+z
     assert bits(mag) in ({b,b+1} if z else {b})
     assert D(bits(u),bits(mag))<=reserve(a,b,z);cases+=1
 print(json.dumps(dict(cases=cases,too_low=0,balanced_128_positive=D(128,128),negative=max(D(128,128),D(128,129)))))
