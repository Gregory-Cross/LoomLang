# Frozen sufficient paper envelope for ordinary typed polynomial input
PROPOSED as an exact-source theorem target; status of kernel joins reported separately. Use only natural arithmetic, finite sums, actual program's immutable site inventory and literal recursive upper counts. The ordinary adapter input is exactly six fields (n,p,a,F+,F−,[(d_i,P_i)]), where all numbers are Nat and each factor is a two-field tuple. No mathematical validity assumed.

## Read the sizes
Let N=max(2,n), P=max(2,p), e=max(1,a), m=number of supplied factors. R=max of 1,n,p,a,F+,F−,m, all d_i and P_i. For canonical packed evidence R can be derived from coefficient widths and radix; for general typed wrong evidence include actual raw naturals, even if an early check will reject. Set M=P^e, T=(N+1)M²+1. A=max(1, all low N+1 digits of F+,F− in radix T), an upper bound on signed input coefficient magnitudes. On any execution reaching the main H calculation the initial natural guards n≥2,p≥2,a>0 succeeded, so these are exactly source values. Set
u=2A+1, V=2(u+N)^N, d0=floor(N/2),
h(u,V,0)=V, h(u,V,d+1)=(u+1)h(u+1,2V,d)+V,
H=h(u,V,d0), D=A(H+1)^N, B=2D+2H+3.
Choose K=max(R+N+m+2, T^(N+2), P^d0+1,(P+2)^2,2M+2, N+3), L=max(K+1,H+1,V+1,u+N+1,(H+1)^N+1,B+1,(M+T+1)(B+1)^(N+1)).
Let b=bits(K), c=bits(L), bits(0)=1. K handles all guard/control, modular parameters and packed products; L also handles height, main/evaluation and signed Horner. Width argument and qualifications in WIDTH.md.

## Invocation limits
Find the longest prefix of factors with positive d_i and cumulative degree t_i≤n. Call its length s. If initial n<2, substitute s=0. Counting index i from 0: let d_i be those eligible degrees and t_i their inclusive prefix sum. For valid calls use s+1; for each eligible factor use:
digits d_i+1; irreduc 1; distinct i+1; trial 1+Σ_{j=1..floor(d_i/2)}(P^j+1); candidate Σ P^j(j+1); remainder Σ P^j(d_i−j+2). For each (factor i,j), add P^j Σ_{l=j..d_i}(l+2) to subMod, and P^j Σ_{l=j..d_i}((l+1)+(l−j+1)) to power (remainder powers). All sums finite, empty sum zero.

There are two direct main digits loops of n+1 (use N+1). maxDig N+2 and max2 2(N+1). Main prime ≤P+1; main height d0+1; main power e+1+2(N+1). Main evaluate 2(N+2). Main target subMod N+2.
Norm calls: one initial irreduc norm and one distinct argument norm of each eligible factor, each subMod length d_i+1→d_i+2 invocations; each distinct of factor i compares against every earlier factor j<i, one norm and d_j+2 subMod; each accepted valid iteration computes one normalized accumulated product, t_i+2 subMod. These are bounds even on early wrong throws/refusals (which simply stop part of the path).
Subsets can be reached only when all supplied factors are eligible and t_last=n. Define E=1 in this case (including positive n), 0 otherwise. Its full binary traversal nodes ≤E(2^(s+1)−1), internal include edges ≤E(2^s−1), leaves≤E2^s. Count one norm and at most N+2 subMod per include edge; group≤E2^s, center≤E2^s(d0+2). Cut-off branches only reduce these counts. In the worst case these counts are not tight because actual degree pruning is not used.
For every helper invocation count its syntactic written sites (each visited at most once per invocation outside subcalls). CaseOf and let are free, but local/literal/primitive/get/length/tuple/call may debit. Outer entry is (1,0). Per site tariff upper for width w≥1 (k_w=bits(4w+4)):

local/literal/call (1,0); compare (4w+4+4k_w,2); add (5w+3+4k_w,w); sub (5w+2+4k_w,w); mul (w²+10w+8k_w,w); divmod (w²+10w+10+8k_w,2w+3); getInside (w+2,0); length (w+1,w); tuple (3w+4,4) (only center triple). case_of/let (0,0).

Use width b on digits,max2,maxDig,subMod,norm,prime,candidate,remainder,trial,irreduc,distinct,valid,subsets; width c on power, evaluate,center,group,heightNat,main. (Power uses c uniformly, deliberately generous; remainder can use separate b in future.) Written-site inventory is counted in inventory.json from exact bound program; allowance = (1,0)+Σ helper count * Σ written sites' cap. This is a fully numerical paper envelope, not an exact price. The implementation formula.py reproduces it independently of the evaluator. It has no adaptive calibration based on measured prices.

Every head, intermediate and result must be within the stated width, and every reached call within the counted finite traversal. The intended universal theorem needs actual source induction to establish these conditions and a termination/Returns join. No claim for arbitrary raw-value shape or physical completion.
