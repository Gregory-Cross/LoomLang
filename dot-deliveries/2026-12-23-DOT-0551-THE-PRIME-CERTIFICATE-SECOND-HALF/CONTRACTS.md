# Source helper contracts (SOURCE guards; INFERENCE formulas)
For well-typed reachable calls, the 12 named definitions owe these actual-return implications (a quantified finite result, no assumption of sufficient grant). R denotes returned value, not a paid stop. Arithmetic use unbounded natural numbers. These contracts do NOT yet constitute a proof from actual Runs.
- addmod(a,b,n), 0≤a,b<n and n>0: R=(a+b)%n. Source s1 add, s5 compare; branch s8 returns sum below n, s9 zero at equality, s10 subtract once above.
- mulstep(x,y,p), 0<p≤y, p a power of 2: if returns (r,z), r=y%p and z=x*(y/p). Base 2p>y, returns (y-p,x). Recursion doubles x,p, receives r'<2p, subtracts p and adds x iff r'≥p.
- mul(a,b): R=a*b. Early 0 and 1, else mulstep(max,min,1). Source comparison chooses order only, commutativity.
- mmstep(x,y,p,n), x<n, n>1: same remainder, z=x*(y/p)%n. Replace doubling/add by bounded addmod; recursion maintains residue bound.
- mmul(a,b,n), a,b<n, n>1: R=a*b%n. Guards return direct zero or other operand for 0/1; else mmstep as above.
- powstep(g,e,p,n), g<n, n>1, 0<p≤e: R=(e%p,g^(e/p)%n). Recursion squares g modulo n and doubles p; combines odd bit with mmul. 
- pow(g,e,n), g<n,n>1: R=g^e%n. e=0 returns1, e=1 returns g (requires range), e=2 calls mmul, else powstep.
- prod(lim,acc,q,k), 0<acc≤lim, q>1: R=acc*q^k if ≤lim else0. Repeated mul then cutoff, k−1 recurrence.
- rows(n,lim,g,fs,i,prev,acc,len): on true, suffix i..len has typed quadruples, increasing q, q<n, 0<k,t≤lim, q*t=lim, child prime true, g^t%n≠1, acc times product suffix=lim. i=len base checks acc=lim; i>len false. Premises lim=n−1, len=tuple length, 1<g<n, i≤len, 0<acc≤lim. Mathematical induction on finite successful recursive call evidence and nested smaller n.
- prime(n,cert): true implies PrimeNat n: n≥2; tag0 leaf exactly n=2, empty tuple; tag1 node n>2 and length2, g valid, nonempty rows, initial i=0 prev=acc=1. rows true and final pow=1. Apply Lucas, recursive children strictly smaller.
- check(input): successful prime.0(empty) implies input = tuple[nat n, case claim 3 0 cert] with prime(n,cert) true. Only this declaration/tag at s34, not composite/unknown. Wrong-kind returns none or rejection, not yes.
- power_demo(input): with three natural fields g,e,n and n>1,g<n returns pow(g,e,n); otherwise no established contract. Not called by check.
All helper facts regarding actual evaluator source remain explicit obligations unless separately proved below. No arbitrary grant or unrestricted addmod claim.
