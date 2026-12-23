import pathlib,sys,json,resource,base64,lzma
P=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(P))
from model import Model,bits
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
old=json.loads((P/'OLD-START.json').read_text());new=json.loads((P/'PROGRAM-E4.json').read_text())
def p(a,b):return bits(2*(bits(a)+bits(b)+2))
def K(a,b):u,v=bits(a),bits(b);return u+v+4+4*p(a,b)+(2*u if u==v else 0)
def A(a,b):u,v=bits(a),bits(b);return u+v+3*(max(u,v)+1)+4*p(a,b)
def S(a,b):u,v=bits(a),bits(b);return 2*u+v+2*(max(u,v)+1)+4*p(a,b)
def T(a,b):return bits(a)+bits(b)+3
def ladder(n,s,w):
 W=2+K(s,n)
 if s>n:return 0,n,W+2+T(0,n)
 q,r,c=ladder(n,2*s,2*w);W+=6+A(s,s)+A(w,w)+c # local n+2+2+call=6
 W+=5+2+K(s,r) # two get position reads+get, comparison reads
 if r<s:return q,r,W+1
 return q+w,r-s,W+8+A(q,w)+S(r,s)+T(q+w,r-s) # get 5 + w read 1 + two sub reads
def oldW(a,b):
 if a==0:return K(a,0)+3
 if b==0:return K(a,0)+2+K(b,0)+3
 return K(a,0)+K(b,0)+K(a,b)+14+ladder(min(a,b),1,max(a,b))[2]
def newW(a,b):
 u,v=bits(a),bits(b);return 2+4*(u+v)+8*p(a,b)+2*u*v
def check(a,b):
 x=Model(old);r=x.call('mul',[a,b]);y=Model(new);s=y.call('mul',[a,b]);pred=oldW(a,b),newW(a,b);agree=(x.W,y.W)==pred and r==s==a*b
 want=a==0 or b==0 and bits(a)>=3
 return dict(a=a,b=b,model=[x.W,y.W],formula=pred,agree=agree,border=(x.W<y.W)==want)
for a in range(33):
 for b in range(33):
  x=check(a,b);print(json.dumps(x));assert x['agree'] and x['border'],x
for width in range(1,1025):
 b=1<<(width-1)
 # extreme skew incl one; no deep recursion
 for a,c in [(0,b),(b,0),(1,b),(b,1),(3,b)]:
  x=check(a,c);print(json.dumps(x));assert x['agree']and x['border'],x
