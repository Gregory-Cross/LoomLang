# 0599 independent three-job forecast and readable algorithms (pre-results)

Read only exact E4 price page SHA256 a34917ad720f6a7dc2c28fc35ec180ebc576fbc53275b8f19bf990c962f4e02d, with its unchanged E3 price rows as previously bound. No author forecast, programs, model, tests or actual execution. Pseudocode uses unary start wrappers unpacking supplied tuple, ordinary calls/tail loops, compare/order analysis, literal naturals and tuple/get. Every `if` on numeric relation means a Compare event and free analysis; `let` structural, actual operands/reads and ordinary calls paid. Numerical tables below operation quotes only except explicitly included get operand reads; not whole-program bill. No native speed/memory claim.

## 1. gcd(3n+1,n)

A general GCD algorithm should not be benchmarked by replacing this particular family with constant1, though gcd(3n+1,n)=1 follows immediately (also n0 gives gcd(1,0)=1). Use same supplied pair x=3n+1,y=n for both, exclude computing 3n+1 from both or charge same common cost. A readable E3-style GCD uses compare/subtract with **early zero and one cases**; for a more universally good old baseline use doubling-based remainder to remove large quotient chunks. E4 Euclid uses division. Pseudocode:

```
gcd_sub(x,y):
  if x==0: return y
  if y==0: return x
  if x==1 or y==1: return 1
  if x==y: return x
  if x>y: return gcd_sub(x-y,y)
  return gcd_sub(x,y-x)

gcd_div(x,y):
  if y==0: return x
  if x==0: return y
  if y==1 or x==1: return 1
  qr=divmod(x,y); r=get(qr,1)
  return gcd_div(y,r)
```

Could consolidate compares to avoid repeated natural equality tests; apply same early zero/one guards to both. For n≥2, subtract path precisely `3n+1 → 2n+1 → n+1 → 1` then early one, 3 subtractions. Euclid one divmod then early1. Omitting early1 in subtract version makes it loop n−1 more times subtracting 1 from n, a strawman if comparing careful programmer. Omitting guards on E4 unnecessarily forms second quotient/remainder for n/1 and charges get. General E3 alternative remainder without native DIVMOD:

```
rem(x,y): # y>0, x≥0
  if x<y: return x
  double= y
  while 2*double<=x: double=double+double
  return rem(x-double,y)
gcd_old(x,y): # same zero/one guard
  return gcd_old(y,rem(x,y))
```

E3 use add(double,double) as same written primitive operand if permitted/paid, else two local reads. For this family doubling finds2n then subtracts2n, then n; check next doubling would exceed; overhead matters, not naive O(n) claim. General complexity of repeated rebuild doubling not optimal but clear. This specific family quotient3 small, so repeated subtraction with early1 may compete with expensive funded division (multiplicative price and two formed naturals+tuple). Do not claim division universally cheaper simply fewer arithmetic events.

Arithmetic-only controls for early-one versions (includes no guard/get/call costs; E4 get remainder adds W3 + reads, so exact measured difference different):

|n|input|E3 three sub quotes W/C (sum)|E4 first divmod W/C|result|
|--:|--|--:|--:|--:|
|0|(1,0)|0/0|0/0|1|
|1|(4,1)|0/0|0/0|1|
|2|(7,2)|32/3+32/2+28/1=92/6|69/6 (q3,r1)|1|
|4|(13,4)|41/4+41/3+37/1=119/8|86/6 (q3,r1)|1|

Without early1, subtraction n2 adds 27/1, E4 adds 60/6 for second 2/1; core119/7 vs129/12 (sub wins on two dimensions). n4 no-early adds31/2+27/2+27/1, core204/13; E4 adds67/7, core153/13. This is a useful small crossover *for that version only*. With careful early1, both asymptotic work O(bits(n)) here because fixed steps, no universal faster big-n by operation count. For generic x≫y with large quotient, E4 Euclid avoids repeated subtraction; for a≈b, funded division cost R+B+K overhead can lose to one subtraction. Hand whole-logic forecast E4 usually fewer guards but compare actual. Natural n0 zero divisor row not a GCD iteration; guard must precede, never use divmod 0 as if remainder decreases. No integer negatives or signed arithmetic.

## 2. Population count of dense alternating row, width n

Use even n powers2 for main panel, packed x pattern high bit1 alternating `10` e.g n4 x10, n8 x170, n16 x43690; least-significant bits [0,1,0,1,...], weight n/2. For odd n high bit1 and alternating down, weight ceil(n/2). Keep ambient n to represent leading zeros if other input family, natural actual width measured not ambient. E3 tuple explicit bits: `sum_bits(B,i,s)` if i=length then s else recurse with i+1 and s+get(B,i); compare guard and add charged, can cache length. E4 packed simple readable `count_shift(x,s)` if x=0 return s else recurse shr(x,1), s+(x&1). That is the tempting compact approach, but long intermediate natural shifts and constructed digits are paid, quadratic in actual width, while tuple gets O(log n) and accumulator bit-width O(log n). E4 improved parallel group count for ready masks M_j (alternating blocks of s ones low half and s zero high half, s=1,2,4,...,n/2):

```
count_groups(x, masks, j, s):
  if j == length(masks): return x
  m=get(masks,j)
  y=(x & m) + ((x >> s) & m)
  return count_groups(y,masks,j+1,s+s)
```

Masks/shift constants may be known public row-shape input; if generated by program, include full cost of generating them. For non-power-of-two n, pad leading zeros to next power2 without changing population, but relevant masks and reservation quotes depend their width. Group count stores count in its s-bit group, add pair no carry to neighboring groups because maximum2s fits2s bits; invariant yields final popcount. Dense alternating after first group each count1 (not all-one input full count2); for j≥1 each s group count s/2 (bit j−1), width before stage A=n−s+j, low-count width L=n−2s+j, mask width M=n−s. Left/right AND quote a+b+2min(a,b)+4bits(2(a+b+2))+1, shift near actual width reserve formula, add old same tariff; construction widths actual L, which may be substantially smaller than row width but repeated. j0 alternating low half all zero, so first AND result width1. Compare against tuple accumulation before choosing favorite; group O(n log n) W/C with high constants and ready-mask overhead, tuple sum O(n log n) W and O(n log n) C (small accumulator widths rather than whole row). Even optimized packed popcount not obviously wins over tuple, especially if output only weight and input already tuple. Packed helps row XOR, not necessarily count.

### n4 concrete operation costs, x10 weight2

Tuple B=[0,1,0,1], each get W4+bits(i) including local tuple and index literal reads. Sum four get22W, accumulator local reads4W, add count (all before width1) 4×24W, result widths1,1,1,2 ⇒ total122W/5C excluding iteration guards/index increments/calls. Unrolled or loop same arithmetic, loop extra. Packed direct shift scan operation-only (no operand reads/control): a4: AND24+SHR30+ADD24=78; a3:23+27+24=74; a2:22+24+24=70; a1:21+17+24=62; total284W/16C (AND four digits, shift result widths3,2,1,1, add result widths1,1,1,2). Could skip final shift on known n, saving17W/1C, still clearly not automatic gain. Parallel masks5 and3:

- s1 x10 width4, mask5 width3: AND x&m=0 W34/C1; SHR=5 W30/C3; AND5&5=5 W33/C3; ADD0+5 W32/C3 ⇒129/10.
- s2 x5 width3, mask3 width2: AND=1 W26/C1; SHR by2=1 (R1) W25/C1; AND1&3=1 W22/C1; ADD1+1=2 W24/C2 ⇒97/5.
- Sum operation quotes226/15, plus reads/calls/mask provision. Better than naive shift, still larger than cheap unrolled tuple tally; careful actual loop comparison may change relative W at small size. For n8 x170 expected4, n16 x43690 expected8. Test all-zero packed0 count0 (early stop), sparse single high bit count1 (Kernighan x&(x−1) may win) so no claim dense formula across all contents. Counting parity only can use XOR folding (different result), popcount cannot substitute parity; two ones and zero both parity0 but counts2 vs0.

## 3. Membership in small set with bits

Represent set of positions i≥0 by natural mask sum 2^i, share actual ambient bound if API has one. E3 list lookup `contains(xs,i,j)` compare `get(xs,j)` until equal, else advance, length check; or pre-sized tuple of membership booleans read by index (E3 direct indexing cheap if dense/small known universe; outside get returns none, convert to false deliberately). E4 `contains_bits(mask,i) = and(shr(mask,i),1)` returns natural0/1 for any natural i, no huge left shift. Wrong-kind input must be checked (don't mistake admitted none for Boolean no). A precomputed mask `and(mask,1<<i)` also works then compare nonzero, but *building* `1<<i` has charged reserve exponential in amount's bit-width and may cause certified work stop, whereas right shift far has R1 and returns0; avoid building a huge mask to test an absent member. If often querying same i, ready mask1<<i is a different cost boundary. For small fixed set one could compare literals without tuple-get/loop; preserve fair baseline.

Own set {0,2,5}, mask37 width6. Compare membership list in order [0,2,5] vs packed operation. Quote-only costs:

|i|expected bit|packed SHR+AND W/C|list Compare-only until hit/end W/C|
|--:|--:|--:|--:|
|0|1|40/6+30/1=70/7|24/2|
|1|0|40/5+29/1=69/6|24/2+23/2+24/2=71/6|
|2|1|38/4+24/1=62/5|23/2+28/2=51/4|
|5|1|36/1+21/1=57/2|24/2+25/2+36/2=85/6|
|6|0|36/1+21/1=57/2|24/2+25/2+36/2=85/6|
|16|0|33/1+21/1=54/2 (far)|30/2+31/2+32/2=93/6|

For i16 width5, compare with element0 width1 pbits16=5 W30, with2 width2 pbits18=5 W31, with5 width3 pbits20=5 W32. For i1 shr x37>>1=18 width5; AND a5,b1 pbits16=5 W=5+4+20=29. i2 x>>2=9; i5 x>>5=1. With list gets/read/branch/loop and final literal, actual list W higher; early hit can still be cheaper. Direct dense tuple bitmap get at i in range W2+bits(i),C0 plus operands, far cheaper than two packed arithmetic events if input ready and representation allowed; large sparse universe tuple huge to store and out-of-bound none handling. Thus packed not universal membership optimization. Test mask0 (always0 even i huge) and singleton high member in sparse universe: list likely best if only one comparison, packed width reserves high bit. Do not confuse set cardinality with max bit index.

No actual programs compiled/run. These precise pseudo-source variants and precomputed tiny inputs should allow independent translator to produce safe actual comparisons. Forecast traps to watch: gcd known family/early termination versus strawman subtraction, parity not popcount and paid intermediate widths/mask setup, membership left-mask creation and dense direct indexing. Price-dependent conclusions only, no physical memory/runtime promise.
