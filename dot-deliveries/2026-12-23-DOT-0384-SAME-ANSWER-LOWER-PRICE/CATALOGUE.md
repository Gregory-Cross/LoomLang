# Thirty optional source changes (PROPOSED; not a licence)
 
SOURCE E3-b tariff. Write q(e)=(W,C) for a complete obtained subexpression; addition componentwise. r=(1,0) read or call. t(v)=h(v)+2,2 case; T(v1...vj)=(Σh+ j+1,j+1). L(j)=(1+bits(j),bits(j)); G(i)=(2+bits(i),0). A(a,b)=(a+b+3(m+1)+4p,bits(x+y)); S(a,b)=(2a+b+2(m+1)+4p,bits(max(x−y,0))); K(a,b)=(a+b+4+4p+2m [if a=b, otherwise +0],2); m=max(a,b), p=bits(2(a+b+2)). h(n)=bits(n)≥1,h(tuple/case)=1. Entry common. Each Δ=old−new, including added reads/calls. Conditions: both starts admitted, no external stop, values pure, operands mentioned terminate and are fully funded in both, resolved binders and no capture, valid root/children, B14 (no live analysis as primitive/get/length operand) respected; new site identities are distinct. Fresh ID/evaluator record/price observability explicitly changed. A local replacement does not change enclosing costs if resulting value equal. For removed subexpressions require termination even if unused, not merely “doesn't matter.” W-saving only if ΔW>0 and report ΔC separately. Some rules improve only under inequalities or are equal-price. No implication for general recursion or refusal.
 
| # | Old → new | Predicate and proof | Δ(W,C) |
|---|---|---|---|
|1| let x=e in x → e | x exactly the fresh binder; returns initializer unchanged | r |
|2| let x=e in f → f | x not free in f; e total and local result unobservable. | q(e) |
|3| let x=y in f(x) → f(y) | y local/literal, all x uses resolved and x only in body; every substituted read costs r, same value. | r |
|4| id(e) → e | plain id(p)=read p, no other body, one arg; transfer returns same value. | 2r |
|5| constfun(e) → literal c | plain body same fixed pooled literal, argument total; result same. | q(e)+r |
|6| f(e1...ek) → body[params←fresh let-bound e_i] | nonrecursive plain body, capture-free, no whole-position change to a self-call; bind all args left-to-right, same reads. | r |
|7| f(e) → direct body substitution | plain body reads parameter exactly once; argument total; substitution moves evaluation but no side effects. B14 checked, no renamed self-jump. | 2r |
|8| f(e) → direct body substitution | parameter occurs k times on selected path; argument same pure total value each time. | r + k r − (k−1)q(e) |
|9| tuple(e,e) → let x=e in tuple(x,x) | e pure total natural or compound (same mathematical content); second formation removed, two reads added. | q(e)−2r |
|10| tuple(e1... with repeated e k times) → shared let | same as9 for k≥2, sibling order allowed and all total. | (k−1)q(e)−k r |
|11| add(x,0) → x | x natural; literal0 read plus priced add; identity. | r+A(a,1) |
|12| add(0,x) → x | same natural predicate, argument order changed, all total. | r+A(1,b) |
|13| sub(x,0) → x | x natural; truncation identity. | r+S(a,1) |
|14| sub(x,x) → literal0 | two equal total naturals, identical expressions as sufficient premise. | 2q(x)+S(a,a)−r |
|15| sub(0,x) → literal0 | natural x total; truncation zero, literal0 retained. | q(x)+S(1,b) |
|16| sub(add(x,y),y) → x | naturals, both occurrences y equal total, no truncation loss. | 2q(y)+A(a,b)+S(bits(x+y),b) |
|17| add(sub(x,y),y) → x | naturals x≥y, otherwise false. | 2q(y)+S(a,b)+A(bits(x−y),b) |
|18| sub(sub(x,y),z) → sub(x,add(y,z)) | naturals truncation (x−y−z)_+ equals (x−(y+z))_+. | S(a,b)+S(bits(max(x−y,0)),c)−A(b,c)−S(a,bits(y+z)) |
|19| add(add(x,y),z) → add(x,add(y,z)) | natural associativity; width changes exact. | A(a,b)+A(bits(x+y),c)−A(b,c)−A(a,bits(y+z)) |
|20| sub(x,y) with x≤y → lit0 | natural inequality proved, both total. | q(x)+q(y)+S(a,b)−r |
|21| compare(x,x) → pooled order.1(empty) | equal naturals, not compound; same mathematical order tag. | 2q(x)+K(a,a)−r |
|22| compare(x,y) known x<y → pooled order.0(empty) | natural, strict proof and total. Similar equal/greater use tags1/2. | q(x)+q(y)+K(a,b)−r |
|23| three tests each obtaining compare(x,y) → once let order=compare(x,y), three reads | three comparisons really reached, operands stable and total; reuse same order value. | 2(q(x)+q(y)+K(a,b))−3r |
|24| two comparisons reached in alternative arms → hoist one compare to common let | exactly one reached on every complete path; same operands before selection, total, stable. | −r (dearer; readability not economy) |
|25| length(tuple(e1...ej)) → pooled j | all children total, tuple length fixed, no alias dependence. | Σq(e_i)+T(v_i)+L(j)−r |
|26| get(tuple(e1...ej), lit i) → e_i | i in range, other children total, tuple constructed then selected field. B14 check. | Σ_{k≠i}q(e_k)+T(v)+r+G(i) |
|27| get(tuple(...), lit i) outside → pooled none | i≥j, all fields total; returns none. | Σq(e_k)+T(v)+(1+bits(i)+1,0) |
|28| choose(make C.tag(v), matching tag→body) → let payload=v in body | constructor known, payload binder renamed, chosen branch only, total. | (h(v)+2,2) |
|29| f(tuple(e1...ej)) reads field i by get → f'(e1,...,ej) reads param i | plain f only accesses i once, tuple never used otherwise, params distinct; replace paired local tuple read/index read/get with local selected param. | T(v)+r+G(i) |
|30| loop repeatedly computes invariant e from fixed params → add extra argument carrying e | n≥1 reached computations, e total and invariant under every jump; caller initially forms one value, loop reads carry for each use and forwards via one local read per subsequent jump. | (n−1)q(e)−(2n−1)r |
 
Rules 23/24 distinguish actual reached comparisons from mutually exclusive alternatives. For 29 a tuple **pattern** does not exist in E3; ordered variable heads match whole tuple as one value, so replacing get by destructuring rule is NOT available. A constructor payload is separable via a ruled head: if f(p) uses choose p known C.tag then a single constructor pattern may install same payload without paid read of p (saving r), only if all incoming values proved matched and other heads/else unnecessary; otherwise unmatched differs. This is a variant of 28/29, not a silently new tuple pattern. For branch moved out of a call, 6/7 splice body only after proving all arguments total and call nonrecursive, or move selection outside a helper that was only passing the already-produced constructor (28). Admission can reject the textual result; keep original if B14 would be violated.
 
Proof of formula book: summing paid events by structural induction; let/choice/transfer are structural, call and reads r. The only removed/added formations are exactly the named operations; widths refer to the actual equal values at each reached row. Where an operation's result replaces another with equal mathematical content, all downstream widths and row conditions match, as long as control depends on mathematical tags/content and not host reference identity. Rules 8–10,18–19,24,30 may cost more, not uniform savings. No universal observational equivalence under resource accounting.
