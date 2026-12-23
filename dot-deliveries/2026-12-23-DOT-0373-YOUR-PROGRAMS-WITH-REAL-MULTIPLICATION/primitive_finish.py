import sys,pathlib,json,time,fcntl
from model import bits
from native_panel import capture
Q=pathlib.Path(sys.argv[1]);newexe=sys.argv[3];lock=sys.argv[4]
pairs=[(0,0),(0,3),(3,0),(1,1),(3,2),(12,5),(2,16),(17,2),(1,32)]
def price(op,x,y):
 a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
 if op=='mul':z=x*y;w=4*(a+b)+8*p+2*a*b;c=bits(z)
 elif op=='divmod':
  if y==0:return '⟨0,'+str(x)+'⟩',a+b+4,3
  q,r=divmod(x,y);z=f'⟨{q},{r}⟩';R=a+4;c=3+bits(q)+bits(r)
  if a<b:w=a+b+R+8*p+2*R
  else:
   B=b+1;K=a-b+1;w=a+b+R+B+8*p+2*B+2*K*(3*B+1)+2*b+3
 elif op=='shl':
  R=a+2**b-1;p=bits(2*(R+2));z=x<<y;w=a+b+R+4*p+b+1+R;c=bits(z)
 elif op=='shr':
  p=bits(2*(a+2));z=x>>y;c=bits(z)
  if b>bits(a):w=a+b+1+4*p+1
  else:
   L=0 if b==1 else 2**(b-1);R=max(1,a-L);w=a+b+R+4*p+b+R
 else:
  z={'and':x&y,'or':x|y,'xor':x^y}[op];R=min(a,b) if op=='and' else m;w=a+b+R+4*p+2*(m+1);c=bits(z)
 return str(z),w,c
done={r['key'] for r in map(json.loads,(Q/'primitive.jsonl').open())}
for op in ('mul','divmod','shl','shr','and','or','xor'):
 for x,y in pairs:
  doc={'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':{'r':['prim',op,['l','q']],'l':['local','d.p'],'q':['literal','y']}}}},'pool':{'y':y},'declarations':{},'builtin_pool':[]}
  value,w,c=price(op,x,y);pred={'value':value,'cost':[w+3,c,4]};key=f'primitive-{op}-{x}-{y}'
  if key in done:continue
  r=capture(newexe,doc,x,key,4,pred)
  r.update(op=op,x=x,y=y);print(json.dumps(r,ensure_ascii=False),flush=True)
