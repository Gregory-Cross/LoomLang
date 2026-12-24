# Old resolved document form: page-only reconstruction

The page assumes WRITE.md rather than stating the old wire grammar. The following are resolved **site graphs**, in an unambiguous pseudocode format, not asserted to be valid JSON documents. In each graph, a site name introduces a single written site, each operand names a site in the same function, and a parameter names the indicated binder. Use the header fields and pools exactly as the three .short files. The only old JSON wire expression stated verbatim on the page is case_of; that node is written in its exact shown shape.

## Guard

main(x) body result:
- result: ["case_of","test","order",[[1,"yes"]],"no"]
- test: compare(left,right)
- left: local(main.x)
- right: literal(two)
- yes: literal(seven)
- no: literal(three)

Expected result: natural 7 for input natural 2. Control: with input three (already in pool), natural 3 on the non-equal branch.

## Range fold, explicit expansion

sum(n) body look:
- look: ["case_of","test","order",[[1,"done"]],"step"]
- test: compare(a,b)
- a: local(sum.n)
- b: literal(zero)
- done: literal(zero)
- step: add(head,tail)
- head: local(sum.n)
- tail: call(sum,dec)
- dec: sub(n2,one)
- n2: local(sum.n)
- one: literal(one)

Expected result: natural 10 (4+(3+(2+(1+0)))) for input natural 4. Control input zero returns natural 0 without a recursive call.

## Tuple fold, explicit expansion

main(x) body total:
- total: call(walk,t,i)
- t: tuple(left,right)
- left: local(main.x)
- right: literal(three)
- i: literal(zero)

walk(t,i) body look:
- look: ["case_of","test","order",[[1,"done"]],"step"]
- test: compare(idx,size)
- idx: local(walk.i)
- size: length(t1)
- t1: local(walk.t)
- done: literal(zero)
- step: add(field,tail)
- field: get(t2,i2)
- t2: local(walk.t)
- i2: local(walk.i)
- tail: call(walk,t3,inc)
- t3: local(walk.t)
- inc: add(i3,one)
- i3: local(walk.i)
- one: literal(one)

Expected result: natural 5 (2+(3+0)) for input natural 2.

The macro expansion follows the page's exact published site IDs and mathematical description, uses separate locals whenever required, and has no reused operand site. It assumes the macro implements the described equal case by case_of, which is a plausible implementation but not explicitly guaranteed by the page.
