# Three complete paper programs (PROPOSED, not concrete source syntax)

These are *definitions of the computation*, not compiled Loom programs. Entry is unary even when its input is ignored: the offer can be the natural 0. Every ordinary helper has positive arity. Naturals are exact; tuple positions are zero-based. In this paper notation:
- `x+y`, `x-y` mean the natural primitives Add and truncated Sub. No negative arguments are needed.
- `v[i]` abbreviates Get with a proven in-range natural index. Every index used below is statically in range or is an increasing loop counter bounded by the tuple length. Get is not an unchecked array access.
- `IF eq(x,y) THEN a ELSE b` is **not** a new eager function. It means `case` on Compare(x,y)'s order tag, with branch order.1 returning `a`, other order alternatives `b`. Likewise `lt` is order.0, `gt` order.2, `le` order.0 or .1; `ne` is the complement of .1. Only the selected expression runs. Compound conditions expand to nested cases, left to right, short-circuit; `and`, `or` are notation, not new forms. `ind(eq(...))` is the same case returning natural 1 or 0.
- `let x=a; b` is lexical binding. Tuple construction uses fixed written positions.
- `FOR i < n FROM s=a: e` means the proposed natural counted-loop rule in LOOP.md 9–11, with increasing i, accumulator s, return e supplying the next accumulator. All finite bounds below are literal and can instead be unrolled into a finite expression with the same mathematical output, **not** the same metered trace. This is not a claim that one current descriptor supports all these forms. E3 EDITION.md 9–15 explicitly excludes counted loop, guard and divmod; let/cases/compare with a3b-pair's analysis are a different route. For these smallest cases literal unrolling plus guard-free cases suffices. Full programs for varying n require a later loop/call configuration and its qualified prices; no installed route asserted.
- Fixed-position tuple updates return newly formed tuples; no mutable array is presumed. For lists declare the two-alternative choice List: nil with empty tuple payload, cons with (head,tail) payload. `nil` and `cons(h,t)` are case constructions. All successful loops return their accumulator, never use a bare structural answer as a distinct paid call position. Each argument as written is its own obtain.

## 1. G01 — rooted forest, n=4, roots 0 and 1

Input: any admitted natural. Output: (count of root-0 component sizes 1,2,3). For concreteness, root-1 size is the complement. A nonroot at v selects exactly one parent (distinct from v); chains must reach a root. Here only vertices 2 and 3 select parents.

```
bump(h,i) =
  IF eq(i,1) THEN (h[0]+1,h[1],h[2])
  ELSE IF eq(i,2) THEN (h[0],h[1]+1,h[2])
  ELSE (h[0],h[1],h[2]+1)

classify(a,b,h) =
  IF eq(a,2) THEN h
  ELSE IF eq(b,3) THEN h
  ELSE IF eq(a,3) AND eq(b,2) THEN h
  ELSE
    let r2 = IF eq(a,3) THEN b ELSE a;
    let r3 = IF eq(b,2) THEN a ELSE b;
    let k = 1 + ind(eq(r2,0)) + ind(eq(r3,0));
    bump(h,k)

top(p) =
  FOR a < 4 FROM h=(0,0,0):
    FOR b < 4 FROM g=h:
      classify(a,b,g)
```

Natural guards used only as paper IF macros; no supplied-membership guard needed. The three early branches cover self links and the unique nonroot cycle. Once accepted, r2 and r3 belong to {0,1}; thus k belongs to {1,2,3}. Independent hand table:

|a (parent of 2)|b (parent of 3)|root-0 size|
|--:|--:|--:|
|0|0|3|
|0|1|2|
|0|2|3|
|1|0|2|
|1|1|1|
|1|2|1|
|3|0|3|
|3|1|1|
|3|2|excluded cycle|

All other seven of the 16 visits have a self link. Hence result (3,2,3), total 8. The mathematical certificate is the histogram plus the two-root size domain and the independent binomial/Prüfer count of each cell; expected cells are 1*1*3=3, 2*1*1=2, 1*3*1=3. This validates the claimed numbers independently, not evidence that this producer actually visited every map (that requires source-to-run evidence).

## 2. C01 — binary necklaces of length 4 and weight 2

Input any admitted natural; output (number of least-period-2 classes, number of period-4 classes). Rotation equivalence, not reflection. Encode each four-bit word as its binary numeral using only add. Natural order is lexicographic on fixed-length binary words; leading zero is included in the mathematical width 4, not the integer's storage width.

```
twice(x)=x+x
enc(a,b,c,d)=twice(twice(twice(a)+b)+c)+d
tally(h,a,b,c,d)=
  IF ne(a+b+c+d,2) THEN h ELSE
  let w=enc(a,b,c,d);
  let s1=enc(b,c,d,a);
  let s2=enc(c,d,a,b);
  let s3=enc(d,a,b,c);
  IF (gt(w,s1) OR gt(w,s2) OR gt(w,s3)) THEN h
  ELSE IF eq(w,s2) THEN (h[0]+1,h[1])
  ELSE (h[0],h[1]+1)

top(p)=
  FOR a<2 FROM h=(0,0):
    FOR b<2 FROM i=h:
      FOR c<2 FROM j=i:
        FOR d<2 FROM k=j:
          tally(k,a,b,c,d)
```

All 16 words visited. Weight-two words: 0011,0110,1100,1001 are one orbit with least rotation 0011 and period 4; 0101,1010 form one orbit with least rotation 0101 and period 2. Weight 2 excludes period 1. Thus (1,1). The independent period certificate derives P(2,1)=2, P(4,2)=6-2=4, and divides respectively by 2 and 4. Equality of rotated representatives does not increase orbit count; one distinct word is visited once.

## 3. F01 — lines in the nine-point affine plane of order 3

Input any admitted natural; output (count, List of index triples), canonical set obtained by lexicographically normalizing the triples and sorting the list; the paper producer list is reverse traversal. Point indices 0..8 encode (x,y) in row-major order x first. Each line has three *distinct* points. In the field of residues modulo 3, three distinct points x,y,z form a line iff x+y+z=0 as a vector: with distinct x,y, x+t(y-x) for t=0,1,2 gives z=2y-x=-x-y, since 2=-1. Conversely z=-x-y lies at the third affine parameter. This direct test is independent of the slope/vertical enumeration used by the certificate checker.

```
points(p)=((0,0),(0,1),(0,2),(1,0),(1,1),(1,2),(2,0),(2,1),(2,2))
rem3(s)=
  IF le(6,s) THEN s-6 ELSE IF le(3,s) THEN s-3 ELSE s
# only sums 0..6 reach rem3
collinear(P,i,j,k)=
  let u=P[i]; let v=P[j]; let w=P[k];
  IF eq(rem3(u[0]+v[0]+w[0]),0)
  THEN IF eq(rem3(u[1]+v[1]+w[1]),0) THEN truth.1(()) ELSE truth.0(())
  ELSE truth.0(())

visit(P,i,j,k,H)=
  IF lt(i,j) AND lt(j,k) THEN
    case collinear(P,i,j,k) of
      truth.1(_): (H[0]+1,cons((i,j,k),H[1]))
      truth.0(_): H
  ELSE H

top(p)=
  let P=points(p);
  FOR i<9 FROM H=(0,nil):
    FOR j<9 FROM J=H:
      FOR k<9 FROM K=J:
        visit(P,i,j,k,K)
```

`points(p)` ignores its argument but top has an ordinary paid argument read; truth cases carry empty tuples. No wildcard ambiguity: `_` denotes a fresh unused binder, not a repeated resolved name. Both alternatives supplied. All ordinary successful calls use separately written argument expressions. An unrolled version preserves mathematical list order, with different records and prices.

The 12 expected sorted triples, grouped by independent direction family:
- vertical: (0,1,2), (3,4,5), (6,7,8)
- horizontal: (0,3,6), (1,4,7), (2,5,8)
- slope 1: (0,4,8), (1,5,6), (2,3,7)
- slope 2: (0,5,7), (1,3,8), (2,4,6)

Each unordered pair appears once: 12 lines times 3 pairs = 36 = choose(9,2), and the unique direction proof identifies exactly one line per pair. Checker can enumerate just the four direction types times three constants, each with three points; compare set equality, certify no duplicate triples, and optionally accumulate pair-incidence counts. Checking count alone would not establish the returned incidence list.

## Which proof is actually checked?

A valid certificate needs a bound statement, object identity and a checker conclusion; it is not just a program returning `truth.1`. For these three fixed finite computations the independent verifier checks the numerical result/list via separate mathematics. These paper programs and their Python controls do not prove native execution or a general Loom program theorem. The actual source-to-record, finite-program termination, exact metering and host evidence are separate obligations.
