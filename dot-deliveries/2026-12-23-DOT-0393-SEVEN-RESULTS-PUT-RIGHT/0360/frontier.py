import graph,sys,json
sys.set_int_max_str_digits(0);sys.setrecursionlimit(30000)
def cost(b):
 a=1<<(b-1);c=dict(f=[0,a,1],kind='factor',a=[0,1],b=[a,1])
 out,m=graph.model(c);assert isinstance(out,graph.Case) and out.ch=='answer' and out.j==0
 return m.W,m.C,m.E
lo=2;hi=2
while cost(hi)[0]<=10_000_000:lo=hi;hi*=2
while hi-lo>1:
 mid=(hi+lo)//2
 if cost(mid)[0]<=10_000_000:lo=mid
 else:hi=mid
for b in (2,1024,lo,hi):
 w,c,e=cost(b);print(json.dumps(dict(width=b,W=w,C=c,E=e,family='F=x(x+2^(b-1))')))
