from native import *
from build_library import B
def S(b,val,ch,builders):
 sid=b.put('placeholder')
 branches=[[j,fn(sid+'.b'+str(i))]for i,(j,fn)in enumerate(builders)]
 b.s[sid]=['case_of',val,ch,branches,None];return sid
def L(b,val,fn):
 sid=b.put('placeholder');body=fn(sid);b.s[sid]=['let',val,body];return sid
def G(b,x,i):return b.put('get',b.R(x),b.L('zero'if i==0 else 'one'))
def F(b,j,r):return b.case('zrow',j,r)
def pair(b,q,r):return b.put('tuple',[q,r])
def alternate(doc):
 x=copy.deepcopy(doc);ds=x['program']['definitions']
 for asum,bsum in itertools.product((0,1),repeat=2):
  n=f'offset{asum}{bsum}';b=B(n,['u','d'])
  def body(t):
   k=G(b,t,0);s=G(b,t,1)
   if not asum:q=F(b,0,k) if not bsum else b.C('packneg',k);r=F(b,0,s)
   else:
    q=F(b,1,k) if not bsum else F(b,0,b.P('add',k,b.L('one')))
    r=F(b,0,b.P('sub',b.P('sub',b.R('d'),b.L('one')),s))
   return pair(b,q,r)
  root=L(b,b.P('divmod',b.R('u'),b.R('d')),body);ds[n]=b.data(root)
 for bs in (0,1):
  n='offset_b'+str(bs);b=B(n,['a','d'])
  def call(j,u):
   return b.C(f'offset{j}{bs}',b.R(u),b.R('d'))
  root=S(b,b.R('a'),'zrow',[(0,lambda u:call(0,u)),(1,lambda u:call(1,u))])
  ds[n]=b.data(root)
 b=B('div_offset',['a','b'])
 def bp(u):
  def y(_):return b.C('offset_b0',b.R('a'),b.R(u))
  def z0(_):return pair(b,F(b,0,b.L('zero')),b.R('a'))
  return S(b,b.P('compare',b.R(u),b.L('zero')),'order',[(0,y),(1,z0),(2,y)])
 def bn(u):return b.C('offset_b1',b.R('a'),b.P('add',b.R(u),b.L('one')))
 yes=S(b,b.R('b'),'zrow',[(0,bp),(1,bn)])
 yes=b.eqone(b.C('z_isint',b.R('b')),yes);yes=b.eqone(b.C('z_isint',b.R('a')),yes)
 ds['div_offset']=b.data(yes);return x
pairs=[(0,0),(7,0),(-7,0),(0,3),(0,-3),(7,3),(7,-3),(-7,3),(-7,-3),(6,3),(6,-3),(-6,3),(-6,-3),(2,5),(2,-5),(-2,5),(-2,-5),(-1,1),(-1,-1),(1,-1)]
if __name__=='__main__':
 x=alternate(new);pathlib.Path('OFFSET-LIBRARY.json').write_text(json.dumps(x,separators=(',',':'))+'\n')
 if sys.argv[1]=='freeze':
  pathlib.Path('OFFSET-FREEZE.json').write_text(json.dumps({'pairs':pairs,'grid':[-32,32],'native':pairs[5:9],'prediction':'same canonical result all; lower cost often, not universal'},indent=2)+'\n')
 else:
  d=wrap(x,'div_offset');old_d=wrap(new,'div');n=0
  for a,b in itertools.product(range(-32,33),repeat=2):
   v=(z(a),z(b));p,c=result(d,v),result(old_d,v);assert p['answer']==c['answer']==show(tuple(map(z,euclid(a,b))));n+=1
   print(json.dumps(dict(a=a,b=b,alt=p,existing=c),ensure_ascii=False),flush=True)
  for i,(a,b) in enumerate(pairs[5:9]):
   v=(z(a),z(b));p=result(d,v)
   print(json.dumps(run(d,v,'offset'+str(i),4,p),ensure_ascii=False),flush=True)
