# Ten explicit hand derivations
Notation P means one owner per parameter; numbers in the recurrence are r, F=1+P+r (plus installed head variables). Literal/local =1. Treat expressions as separate written occurrences. These definitions specify frame reservation, not equal prices or total live V. Values can alias. All examples are proposed successor semantics.

| definition | steps | F |
|---|---|---:|
| f(p)=p | r(p)=1; P=1; 1+1+1 | 3 |
| f(p)=tuple() | empty list max(1,empty)=1; P=1 | 3 |
| f(p)=tuple(p,p,p,p) | local each 1; max(1,1,2,3,4)=4; base2 | 6 |
| f(p)=tuple(p,tuple(p,p,p)) | inner max(1,2,3)=3; outer max(1,1,1+3)=4; base2 | 6 |
| f(p)=let x=tuple(p,p,p) in x | init3, body1; max(3,1+1)=3; base2 | 5 |
| f(p)=let x=p in let y=p in tuple(x,y,p) | tuple3; inner let max(1,1+3)=4; outer max(1,1+4)=5; base2 | 7 |
| f(p)=g(p,tuple(p,p)) | tuple2; args max(1,1,1+2)=3; caller base2. g(a,b)=a has F=1+2+1=4, independent | 5 |
| f(p)=analysis p as option {1(x):tuple(p,x),else:tuple(p,p,p)} | subject1, mapped1+2=3, else3, max=3; base2 | 5 |
| f(p)=analysis p as option {1(x):f(x),else:0} | self call r1; mapped1+1=2; subject1, else1; max2; base2; tail reserves no additional F | 4 |
| f(p) defined by heads option.0()->0; option.1(x)->tuple(x,x,x) | head vars 0/1; r1/3; max(0+1,1+3)=4; hidden P1; 1+1+4 | 6 |

## Reader examples, independently hand solved before feedback
A: tuple(p,q)=2. get(x,p)=2. tuple(x,get(x,p),q)=max(1,1+2,2+1)=3; let=max(2,1+3)=4; k=2 => F=7.
B: subject x=1; mapped arm binder+tuple(x,y)=1+2=3; else triple=3; analysis r=3. First head v0+r1=1, second v1+r3=4; k=1 => F=6.

## Separating changes
- Independent lets: expression let x=tuple(p,p,p,p,p) in let y=p in tuple(x,y) has r=max(5,1+max(1,1+2))=5, F=7. Swapping independent initializer order gives r=max(1,1+max(5,1+2))=6, F=8. Same final content, different schedule of holders. At entry L=7 and ample W/C first can enter, second refuses; neither claim about eventual success at L=7 (formation may need more).
- Renaming parameters, lets, sites without altering binding/edges leaves recurrence unchanged by induction (not record byte identity).
- Wrapping p in let x=p in x changes r=1 to2, F=3→4; added paid read, same returned content. Wrapping a value in a unary nesting can leave r=1 while growing continuation depth; good reason not to conflate F with physical stack.
- Calls inside arguments: f(p)=g(p,h(p)), all arity targets 1 or2. Caller r=2, F4, h's room added while p waits in f, then g room added after h returns; no simultaneous h/g unless h itself calls g. Tail to self f(p)=f(p) r1,F3: one live frame at unbounded visits, bounded by W; wrap in tuple(f(p)) r1,F3 but recursive call no longer whole-result and stacks frames.
- Nested analysis: analysis p as option {1(x):analysis x as option {1(y):tuple(x,y),else:0},else:0} gives inner max(1,1+2,1)=3; outer max(1,1+3,1)=4; F=6. Both chosen binders coexist, subject ownership released.
- Ruled heads: two equal arguments remain two hidden parameter owners; each variable position adds one. Failed candidate head temporary matching workspace is not committed room; separate bound. Rule selection itself no W/C row. Nearest unmatched failure retains original vector through projection.

## Three alternatives (all proposed, no adoption)
1. U(d)=1 for each open activation (including entry). N-ary tuple of local reads has U1 but N distinct waiting positions; at one frame ratio ≥N. A fixed admitted program still bounds the constant by its largest arity/room.
2. A(d)=1+k+2s+v, with s=sum of expanded expression occurrence positions over all written bodies (including each repeated primitive position subtree), v=sum of variable positions over all written heads. This fixed allocate-every-site bound overcounts mutually exclusive branches and values released before next child. Arbitrarily long chain of unary case wrappers has r=1 but s→∞; unused branch with arbitrarily many positions similarly raises A. It is easy to compile static slots but unfairly penalizes paths never taken.
3. K(d)=F(d)+D(d), where D is the maximum number of simultaneously pending continuation nodes in one written body's descent (max expression depth minus1, count each nonleaf descent edge, not call traversal). This portable explicit-stack layout adds one bounded-width control cell per suspended expression; useful upper layout model, not actual OCaml/C allocation theorem. A deep unary chain with only one value at a time gives K/F arbitrarily large if frames are implemented with threaded static continuation addresses rather than a control entry for each nested unary operation. Conversely F can understate K by arbitrary factor in the explicit interpreter. Compiled static PC flow can compress the chain; actual bytes and machine slots are representation decisions. A dynamic exact live-holder count instead of reserve could admit programs that F refuses at entry even though a real path is cheap, but would change stopping moment and require every owner acquisition to check L, including structural transitions. Not a fourth measured arm.
