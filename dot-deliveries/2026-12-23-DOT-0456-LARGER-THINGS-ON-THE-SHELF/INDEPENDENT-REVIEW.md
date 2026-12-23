Independent reader (no new implementation read) selected shortest-walk old ineq. Replaced:
```
le(add(add(get(b,0),get(a,1)),get(w,1)),
   add(add(get(a,0),get(w,0)),get(b,1)))
```
with:
```
let lhs=add(add(get(b,0),get(a,1)),get(w,1)) in
let rhs=add(add(get(a,0),get(w,0)),get(b,1)) in
le(lhs,rhs)
```
Preserves finiteEdge s056 after forward/backward closures and S∩T, path attainment/shape guards, same returned content sufficiently granted. Two lets + two paid local reads; no new tuple. Original le keeps lhs waiting throughout RHS, new names released after result; le opened only after RHS compute. walk s030 already tail, base s051 tuple essential. Paper check, no independent exact W/C or whole-record size prediction. The delivered generic ANF extends that principle to all six graphs, including nested operands.
