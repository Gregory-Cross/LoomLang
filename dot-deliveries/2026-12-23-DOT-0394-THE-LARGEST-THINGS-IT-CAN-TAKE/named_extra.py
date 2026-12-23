# Reuse trial transport; inject only two source-generated document families.
import run,generate,resource,json
old=run.make
def make(f,n):
 if f=='reserved-compact':
  d,_,w,v=old('reserved-grounds',2)
  p=d['pool'];prev='bad';powers=['bad']
  for i in range(1,n.bit_length()):
   p['d'+str(i)]=['tuple',[prev,prev]];prev='d'+str(i);powers.append(prev)
  p['t']=['tuple',[powers[i] for i in range(len(powers)) if n>>i&1]]
  d['start']=f+'-'+str(n)
  return d,generate.canonical(d),w,v
 if f=='entry-arity':
  d,_,w,v=old('definitions',0);d['program']['definitions']['main']['parameters']=['x']+(['y'] if n==2 else []);d['start']=f+'-'+str(n)
  return d,generate.canonical(d),w,v
 return old(f,n)
if __name__=='__main__':
 run.make=make;resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 for f,ns in [('reserved-compact',[100000,100001]),('entry-arity',[1,2])]:
  for n in ns:run.emit(run.trial(f,n))
