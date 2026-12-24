# Packed path envelope forecast

Source fixed to prior 0626 packed.json and its generate.py. Scope shaped naturals with 0≤k≤n, tuples of lengths n,n,k, packed rows each <2^n, colour and clique numbers of width at most bits(max(n,5)); in particular every valid graph and legal-range evidence. A malformed unbounded payload cannot have a universal n,k-only finite price. The bound below is for completed paths in the bounded domain; the exact recurrence gives all other finite prices.

Write A=n(n−1)//2 and B=k(k−1)//2, using natural 0 for the zero cases. Entry, reads and call transfer cost (1,0), denoted U. G=get, L=length, X=ordinary compare, Y=the row self comparison, S=sub, H=shr and D=and. Each row counts one nonterminal invocation after taking the full passing branch, with recursive/inner call transfer included but not their invocations. Each terminal invocation has U=3, X=1 and no other charge. In edges, include the optional colour comparison even if a nonedge; it cannot make a path cheaper elsewhere or increase the number of remaining iterations. An earlier rejection returns one value instead of a remaining tree, so its path is covered. In ordinary loops all counts descend. The macro counts from generate.py and packed graph:
 
| Segment | U | G | L | X | Y | S | H | D |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| main incl entry | 97 | 5 | 4 | 25 | 0 | 0 | 0 | 0 |
| rows | 29 | 3 | 0 | 6 | 1 | 1 | 1 | 0 |
| graph | 31 | 1 | 0 | 5 | 0 | 1 | 1 | 1 |
| sym | 32 | 2 | 0 | 3 | 0 | 1 | 2 | 2 |
| colours | 20 | 1 | 0 | 5 | 0 | 1 | 0 | 0 |
| edges | 34 | 3 | 0 | 6 | 0 | 1 | 1 | 1 |
| colourGraph | 19 | 0 | 0 | 3 | 0 | 1 | 0 | 0 |
| cliqueMembers | 20 | 1 | 0 | 5 | 0 | 1 | 0 | 0 |
| cliquePairs | 33 | 3 | 0 | 5 | 0 | 1 | 1 | 1 |
| cliqueGraph | 19 | 0 | 0 | 3 | 0 | 1 | 0 | 0 |
| any empty loop | 3 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |

Multiplicities: main=1; rows/graph/colours/colourGraph=n; cliqueMembers/cliqueGraph=k; sym/edges=A; cliquePairs=B; base invocations=6+2n+k. The full count bounds are:
U=115+105n+42k+66A+33B; G=5+5n+k+5A+3B; L=4; X=31+21n+9k+9A+5B; Y=n; S=4n+2k+2A+B; H=2n+3A+B; D=n+3A+B.
 
Set r=max(1,n), l=bits(max(5,n)), p=bits(4l+4), q=bits(4r+4).
 
Charge each U=1/0; G=(2+l,0); L=(1+l,l); X=(4l+4+4p,2); Y=(4r+4+4q,2); S=(5l+4p+2,l); H=(3r+2l+4bits(2(r+2)),r); D=(r+4+4bits(2(r+3)),1).
 
The proposed allowance is these eight count×price terms summed coordinatewise. This is wide enough for every passing shaped certificate, any earlier return in the capped input domain, and the regular n=k=0 case. It is a logical grant, not a host, stack, physical memory or duration guarantee. Test source-derived count vector against this formula on K_n and complete k-partite inputs; require exact equality on K_n and componentwise upper elsewhere. Test allowance ratios on the frozen 0626 usual family and added graphs supplied by lead without changing candidate. Distinguish actual cost and error/funding stop. No unbounded n,k-only ratio claim on early failures.
