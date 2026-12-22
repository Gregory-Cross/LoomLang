# Two complete small-case paper programs: T and Y

SOURCE · `compiler/m2/editions/E3/EDITION.md`, E3-a, E3-d, B14; `reference/ocaml/PROGRAM-INPUT.md`, “E3 case formation and comparison” and “Case analysis and rules”: use the a3b-pair profile, natural literals, locals, ordinary calls, lets, tuple constructor, comparison of naturals and exhaustive case analysis. Comparison gives order.0 (less), order.1 (equal), order.2 (greater). B14 rejects analysis reached by looking through sequences of let bodies at a live add/sub/compare/get/length operand; it does not inspect through calls for that test. Do not use even the latter exception: in the paper bodies every primitive operand is a fresh local read, parameter read, or natural literal. No analysis or a let-containing-analysis appears beneath a primitive. Every case analysis sits in a whole-body or whole-let-body continuation. No loop, guard, divmod, pattern rule, nullary call, or unlisted primitive.

Notation: `def f(x,y)=e` is one plain definition with ordered parameters and a root expression. `let x=e; e'` binds x in e' only. `case o of 0:e0 | 1:e1 | 2:e2` is exhaustive `case_of` on built-in order, all payload binders fresh and unused. Add/sub/compare are the listed two-operand prim, not macros with hidden control. Each written use is a distinct local occurrence. Numerals are natural catalogue literals; tuples are ordered `tuple` expressions. Calls resolve to the closed set of definitions printed below. Both programs have one unary entry with admitted natural 0, unused; no schedule cut, and a sufficient but **unspecified** grant. These are full mathematical paper programs (not actual input JSON, installed descriptor, encoded receipt, build, measured charge or execution claim). A separate admission/wire replay with a bound grant and exact catalogue remains to do. Neither program assumes syntactic-totality certification for its runtime; the named definitions form finite acyclic call graphs.

## Common helpers (include in either program)

```
def eq(x,y) =
  let o=compare(x,y);
  case o of 0:0 | 1:1 | 2:0

def nz(x) =
  let o=compare(x,0);
  case o of 0:0 | 1:0 | 2:1

def sum3(x,y,z) =
  let t=add(x,y);
  add(t,z)

def sum4(w,x,y,z) =
  let t=sum3(w,x,y);
  add(t,z)

def sum6(a,b,c,d,e,f) =
  let p=sum3(a,b,c);
  let q=sum3(d,e,f);
  add(p,q)
```

## T: tree entries at n=4

A candidate is six bits in edge order 01,02,03,12,13,23. The target t is the number of leaves (2 or 3). Each vertex degree is one sum of three flags. A graph on four vertices with 3 edges and no isolated vertex is connected: a disconnected graph with no isolated vertex must split into two 2-vertex components, each with at most one edge. A connected graph with exactly 3 edges is a tree. With four vertices the only possible tree shapes are a star (3 leaves, diameter 2, distance sum 9) and a path (2 leaves, diameter 3, distance sum 10). Thus counting by leaves determines the entire target table at this size, not at larger n.

```
def degree_filter(t,a,b,c,d,e,f) =
  let d0=sum3(a,b,c);
  let d1=sum3(a,d,e);
  let d2=sum3(b,d,f);
  let d3=sum3(c,e,f);
  let k0=nz(d0);
  let k1=nz(d1);
  let k2=nz(d2);
  let k3=nz(d3);
  let k=sum4(k0,k1,k2,k3);
  let o=compare(k,4);
  case o of
    0:0 |
    1:let l0=eq(d0,1);
      let l1=eq(d1,1);
      let l2=eq(d2,1);
      let l3=eq(d3,1);
      let l=sum4(l0,l1,l2,l3);
      eq(l,t) |
    2:0

def classify(t,a,b,c,d,e,f) =
  let k=sum6(a,b,c,d,e,f);
  let o=compare(k,3);
  case o of 0:0 | 1:degree_filter(t,a,b,c,d,e,f) | 2:0

def e5(t,a,b,c,d,e) =
  let l=classify(t,a,b,c,d,e,0);
  let r=classify(t,a,b,c,d,e,1);
  add(l,r)

def e4(t,a,b,c,d) =
  let l=e5(t,a,b,c,d,0);
  let r=e5(t,a,b,c,d,1);
  add(l,r)

def e3(t,a,b,c) =
  let l=e4(t,a,b,c,0);
  let r=e4(t,a,b,c,1);
  add(l,r)

def e2(t,a,b) =
  let l=e3(t,a,b,0);
  let r=e3(t,a,b,1);
  add(l,r)

def e1(t,a) =
  let l=e2(t,a,0);
  let r=e2(t,a,1);
  add(l,r)

def e0(t) =
  let l=e1(t,0);
  let r=e1(t,1);
  add(l,r)

def start(input) =
  let paths=e0(2);
  let stars=e0(3);
  tuple(paths,stars)
```

Execution reasoning: e0 has 64 leaf candidates per target; exactly 20 have 3 flags set. Four of these are triangle-with-isolate and are refused. Each of four choices of centre gives one star. Each orientation of an ordered path gives two orders of the same undirected tree, 4!/2=12 paths. The output is tuple(12,4). Source-matching table: TABLES.json, T, [4]. The paper program differs from Python's n−1 subset census because it visits all 64 masks and explicit degree constraints. T's general second method is Prüfer decoding; the paper program's small-scope proof is independent of decoding.

## Y: the triomino table at n=3

Exactly the six candidate shapes in their true translation-normalized bounding rectangles: 1×3, 3×1, and four ways to omit one corner from 2×2. Proof of completeness: any connected 3-square shape admits a 2-edge spanning tree, so its width plus height is at most 4. A rectangle of area at least 3 within that bound is one of those three. For any three distinct squares, adjacency is a simple triangle-free graph (the sum of integer coordinates changes parity along each adjacency). Thus connected iff there are exactly two adjacency edges; this implies perimeter 4·3−2·2=8 and exactly one articulation square. Rectangular candidates below are exhaustive and unique up to translation, not up to rotations or reflections. All coordinate arithmetic uses naturals.

```
def absdiff(x,y) =
  let p=sub(x,y);
  let q=sub(y,x);
  add(p,q)

def near(ax,ay,bx,by) =
  let dx=absdiff(ax,bx);
  let dy=absdiff(ay,by);
  let d=add(dx,dy);
  eq(d,1)

def shape(ax,ay,bx,by,cx,cy) =
  let p=near(ax,ay,bx,by);
  let q=near(ax,ay,cx,cy);
  let r=near(bx,by,cx,cy);
  let k=sum3(p,q,r);
  eq(k,2)

def start(input) =
  let a=shape(0,0,1,0,2,0);
  let b=shape(0,0,0,1,0,2);
  let c=shape(0,0,0,1,1,0);
  let d=shape(0,0,0,1,1,1);
  let e=shape(0,0,1,0,1,1);
  let f=shape(0,1,1,0,1,1);
  let count=sum6(a,b,c,d,e,f);
  tuple(8,1,count)
```

Execution reasoning: each shape contains exactly two adjacency pairs, so all six score 1 and output is tuple(8,1,6). The count is exactly the only stratum at area three. Source-matching table: TABLES.json, Y, [3]. Independent Python method uses arbitrary connected growth with normalization, then union-based articulation testing rather than this tiny rectangle proof. `sub` is truncated as specified in PROGRAM-INPUT.md's E3 primitive paragraph; sub(x,y)+sub(y,x)=|x−y| for naturals.

## Evidence limits

SOURCE · `docs/spec/evaluator/CERTIFICATE.md`, “Syntactic totality” distinguishes the certificate of termination from a successful metered run. `docs/spec/evaluator/EVIDENCE.md` describes recording checked evidence, not a license to infer an installed execution from paper. `docs/spec/evaluator/ANALYSIS.md`, “Transition” distinguishes analyzed subject from selected branch; the paper programs explicitly obtain the comparison result before the analysis. PROPOSED · A native follow-up would encode these definitions, bind exact source/input/edition/model and observer, derive sufficient allowances from event rules, and compare returned values and private events independently. An exact count mismatch is a finding, not a reason to adjust a program. This card does not run that follow-up or certify source→graph correspondence.
