"""Measure source sweep iterations via counter-only instrumented copy, not host cycles."""
import pathlib,ctypes as c,sys,json,collections,hashlib
import model
P=pathlib.Path(__file__).resolve().parent
S=next((P.parent/'inputs/dot-deliveries').glob('*0407*'));T=P.parent/'gridbuild';T.mkdir(exist_ok=True)
def prepare():
 for fn in ('m1_nat.c','m1_nat.h','nat7.h'):(T/fn).write_bytes((S/fn).read_bytes())
 s=(S/'nat7.c').read_text()
 # Every counted sweep advances the counter exactly once per logical iteration.
 s=s.replace('#include <stdint.h>','#include <stdint.h>\nuint64_t grid_steps;')
 repl={
 'for(size_t k=0;k<a+b;k++) {':'for(size_t k=0;k<a+b;k++) { ++grid_steps;',
 'if(lo<=hi) for(size_t i=lo;;i++) {':'if(lo<=hi) for(size_t i=lo;;i++) { ++grid_steps;',
 'for(;;) {':'for(;;) { ++grid_steps;',
 'for(size_t i=0;i<w;i++)set(&tmp,i,logic(k,get(x,i,a),get(y,i,b)));':'for(size_t i=0;i<w;i++){++grid_steps;set(&tmp,i,logic(k,get(x,i,a),get(y,i,b)));}',
 'for(size_t i=b;i--;) {':'for(size_t i=b;i--;) { ++grid_steps;',
 'if(!zero)for(size_t i=0;i<w;i++) {':'if(!zero)for(size_t i=0;i<w;i++) { ++grid_steps;',
 'for(size_t i=B;i--;)set(s,i,i<b-1?get(x,i+K,a):0);':'for(size_t i=B;i--;){++grid_steps;set(s,i,i<b-1?get(x,i+K,a):0);}',
 'for(size_t k=K;k--;) {':'for(size_t k=K;k--;) { ++grid_steps;',
 'for(size_t i=B;i--;)set(s,i,i?get(s,i-1,B):get(x,k,a));':'for(size_t i=B;i--;){++grid_steps;set(s,i,i?get(s,i-1,B):get(x,k,a));}',
 'for(size_t i=B;i--;) {':'for(size_t i=B;i--;) { ++grid_steps;',
 'for(size_t i=0;i<B;i++) {':'for(size_t i=0;i<B;i++) { ++grid_steps;'
 }
 for a,b in repl.items():assert a in s,a;s=s.replace(a,b)
 (T/'nat7.c').write_text(s)
def run():
 class Nat(c.Structure):_fields_=[('count',c.c_size_t),('limbs',c.POINTER(c.c_uint32))]
 N=c.POINTER(Nat);lib=c.CDLL(str(T/'grid.so'));lib.m1_nat_clear.argtypes=[N];ctr=c.c_uint64.in_dll(lib,'grid_steps')
 def nat(x):
  n=max(1,(x.bit_length()+31)//32);a=(c.c_uint32*n)(*[(x>>(32*i))&0xffffffff for i in range(n)]);return Nat(n,a),a
 def val(x):return sum(int(x.limbs[i])<<(32*i)for i in range(x.count))
 outcomes=[];sums=collections.defaultdict(lambda:collections.Counter())
 for x,y in [(x,y)for x in range(32)for y in range(32)]+[(x,y)for w in (31,32,33,63,64,65)for x in (0,1,(1<<w)-1,1<<w)for y in (0,1,3,31)]:
  X,xa=nat(x);Y,ya=nat(y)
  for op in ('mul','divmod','shl','shr','and','or','xor'):
   f=getattr(lib,'n7_'+op);f.restype=c.c_bool;f.argtypes=[N,N,N,N] if op=='divmod' else [N,N,N];z=Nat();r=Nat();ctr.value=0
   ok=f(c.byref(z),c.byref(r),c.byref(X),c.byref(Y)) if op=='divmod' else f(c.byref(z),c.byref(X),c.byref(Y));assert ok
   count=ctr.value;got=(val(z),val(r)) if op=='divmod' else val(z)
   iv=model.invoice(op,x,y,'x','y');expect=iv['result'][0];assert got==expect,(op,x,y)
   gamma=iv['price']['gamma'];a,b=model.B(x),model.B(y);extra=3 if op=='divmod' and y!=0 and a>=b else 0
   logical=count+extra
   # Short/zero paths have no counted core sweep. They are helper copies, not integrated semantic transfer.
   cmp=not(op=='divmod' and (y==0 or a<b))
   if cmp:assert logical<=gamma,(op,x,y,count,gamma)
   outcomes.append(dict(operation=op,x=x,y=y,source_count=count,tuple_actions=extra,gamma=gamma,work=iv['w'],construction=iv['c'],comparable=cmp))
   s=sums[op];s['pairs']+=1;s['compared']+=cmp;s['source_steps']+=count;s['gamma']+=gamma;s['work']+=iv['w'];s['tuple_actions']+=extra
   lib.m1_nat_clear(c.byref(z));lib.m1_nat_clear(c.byref(r))
 (P/'GRID.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in outcomes))
 (P/'GRID-SUMMARY.json').write_text(json.dumps(sums,indent=2,sort_keys=True)+'\n')
 print(dict(sums))
if __name__=='__main__':globals()[sys.argv[1]]()
