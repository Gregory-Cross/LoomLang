"""New tail candidate and one-pass explicit work-list contrast (resolved generator).
Uses only digest-bound 0435's graph constructor and certificate data/oracle."""
import pathlib,sys,json,copy,hashlib
Q=pathlib.Path(__file__).resolve().parent.parent
D=Q/'delivery'
sys.path.insert(0,str(next((Q/'inputs/dot-deliveries').glob('*0435*'))))
import checker as S
import run as R
def tail_power(p):
 a,e,n,b,q,r=map(S.V,['a','e','n','b','q','r'])
 # r*a^e (mod n) invariant; q=e>>1; avoid redundant square after last bit.
 # repeated recursion only in a result arm. For r's let, analysis arms are values.
 p.d('pow_loop','a e n b',
  S.Eq(e,S.L(0),b,
    S.Let('r',S.Eq(p.bitand(e,S.L(1)),S.L(0),b,p.rem(p.m(b,a),n)),
      S.Let('q',p.shr(e,S.L(1)),S.Eq(q,S.L(0),r,S.C('pow_loop',p.rem(p.m(a,a),n),q,n,r))))))
 p.d('powmod','a e n',S.C('pow_loop',a,e,n,S.L(1)))
def prime(kind,style):
 p=S.Program('a4-pair')
 (p.prime if kind=='prime' else p.factor)()
 if style=='tail':tail_power(p)
 return p
def standalone_power(style):
 p=S.Program('a4-pair');p.primes()
 for k in ['prime_step','prime_loop','gcd']:p.defs.pop(k)
 if style=='tail':tail_power(p)
 a=S.V('a');p.d('entrypoint','a',S.C('powmod',S.G(a,S.L(0)),S.G(a,S.L(1)),S.G(a,S.L(2))))
 return p
def tree(style):
 # type: a leaf is (0, empty, empty), fork (1, child, child).
 # todo is () or (tree, todo), i.e. nested pairs, not a new primitive.
 p=S.Program('a4-pair')
 x,t,w,v,z=map(S.V,['x','t','w','v','z'])
 if style=='old':
  p.d('walk','t',S.Eq(S.G(t,S.L(0)),S.L(0),S.L(1),S.Add(S.C('walk',S.G(t,S.L(1))),S.C('walk',S.G(t,S.L(2))))))
  p.d('entrypoint','x',S.C('walk',x))
 else:
  p.d('walk','w v',S.Eq(S.Len(w),S.L(0),v,S.Let('t',S.G(w,S.L(0)),S.Let('z',S.G(w,S.L(1)),
    S.Eq(S.G(t,S.L(0)),S.L(0),S.C('walk',z,S.Add(v,S.L(1))),S.C('walk',S.T(S.G(t,S.L(1)),S.T(S.G(t,S.L(2)),z)),v))))))
  p.d('entrypoint','x',S.C('walk',S.T(x,S.T()),S.L(0)))
 return p
def emit(name,p,data,expected,metadata):
 d=p.document(data,name);d['batch']='DOT0462'
 raw=S.enc(d);out=D/'generated'/f'{name}.json';out.write_bytes(raw)
 metadata.append(dict(name=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),expected=expected,definitions=len(p.defs),sites=sum(len(x['sites'])for x in d['program']['definitions'].values())))
def main():
 d=D/'generated';d.mkdir(exist_ok=True);meta=[]
 primes,_=R.chain()
 chain=primes[200][0]
 for i,(n,k,a) in enumerate(chain):
  digits=len(str(n));v=[chain[:i+1],n];assert R.oracle_prime(v)==1
  # Every generated prime chain prefix, including smallest 2-digit.
  if digits in (3,5,9,17,33,50,100,200):
   for s in ('old','tail'):emit(f'prime{digits}-{s}',prime('prime',s),v,1,meta)
 pref={len(str(n)):[chain[:i+1],n] for i,(n,k,a) in enumerate(chain)}
 for d1,d2 in ((17,17),(17,33),(50,100),(100,200)):
  u,v=pref[d1],pref[d2]
  data=[u[1]*v[1],u[1],v[1],u[0],v[0]];digits=len(str(data[0]));assert R.oracle('factor',data)
  for s in ('old','tail'):emit(f'factor{digits}-{s}',prime('factor',s),data,1,meta)
 v=copy.deepcopy(primes[50]);v[1]+=1;assert R.oracle_prime(v)==0
 for s in ('old','tail'):emit(f'prime50-wrong-{s}',prime('prime',s),v,0,meta)
 v=[[row.copy()for row in chain[:2]],chain[1][0]];v[0][1][2]=1;assert not R.oracle_prime(v)
 for s in ('old','tail'):emit(f'prime-small-wrong-{s}',prime('prime',s),v,0,meta)
 for a,e,n in [(0,0,2),(0,1,2),(2,0,3),(2,1,3),(2,2,3),(3,7,13),(17,61,33)]:
  for s in ('old','tail'):emit(f'power{a}-{e}-{n}-{s}',standalone_power(s),[a,e,n],1 if e==0 else pow(a,e,n),meta)
 for depth in (0,1,2,5,7):
  t=[0,[],[]]
  def full(k):
   if k==0:return t
   return [1,full(k-1),full(k-1)]
  for s in ('old','tail'):emit(f'tree{depth}-{s}',tree(s),full(depth),2**depth,meta)
 (D/'GENERATED-BINDINGS.json').write_text(json.dumps(meta,indent=2)+'\n')
 print('generated',len(meta),'starts')
if __name__=='__main__': main()
