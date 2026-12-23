# Complete proposed E3 definitions

Each case arm covers the choice, with a fresh written payload binder; dotted names and occurrence IDs in the JSON are resolved by the generator. Literals nil, true, false, none, invalid, closed are distinct admitted pool references, respectively list.0(eps), truth.1(eps), truth.0(eps), option.0(eps), answer.0(eps), answer.1(eps), eps is the empty tuple. A list cons is a paid case + tuple formation; no hidden operation. Parenthesized tuples are written tuples. Every repeated expression is a separate occurrence. The two declared choices are list/2 and answer/3, built-ins are not redeclared. Input is a tuple of tuples of naturals. Output answer.2 encodes a mate by labelled transversals, answer.1 means exhaustive closed, answer.0 malformed within that domain. Actual E3 descriptor and reader NOT RUN.

```text
main(g) = let n = length(g) in case compare(n, 0) of order.0(z0) => case rowsok(g, n, 0) of truth.0(zz0) => invalid | truth.1(zz1) => let gs = groups(g, n, n, nil) in let ans = cover(gs, nil) in case ans of option.0(no) => closed | option.1(yes) => answer.2(yes) | order.1(z1) => invalid | order.2(z2) => case rowsok(g, n, 0) of truth.0(zz0) => invalid | truth.1(zz1) => let gs = groups(g, n, n, nil) in let ans = cover(gs, nil) in case ans of option.0(no) => closed | option.1(yes) => answer.2(yes)

rowsok(g, n, r) = case compare(r, n) of order.0(z0) => case compare(length(get(g, r)), n) of order.0(z0) => false | order.1(z1) => case rowok(g, n, r, 0) of truth.0(zz0) => false | truth.1(zz1) => rowsok(g, n, add(r, 1)) | order.2(z2) => false | order.1(z1) => true | order.2(z2) => case compare(length(get(g, r)), n) of order.0(z0) => false | order.1(z1) => case rowok(g, n, r, 0) of truth.0(zz0) => false | truth.1(zz1) => rowsok(g, n, add(r, 1)) | order.2(z2) => false

rowok(g, n, r, c) = case compare(c, n) of order.0(z0) => let x = get(get(g, r), c) in case compare(x, n) of order.0(z0) => case earliercol(g, r, c, x) of truth.0(zz0) => false | truth.1(zz1) => case earlierrow(g, r, c, x) of truth.0(zz0) => false | truth.1(zz1) => rowok(g, n, r, add(c, 1)) | order.1(z1) => false | order.2(z2) => false | order.1(z1) => true | order.2(z2) => let x = get(get(g, r), c) in case compare(x, n) of order.0(z0) => case earliercol(g, r, c, x) of truth.0(zz0) => false | truth.1(zz1) => case earlierrow(g, r, c, x) of truth.0(zz0) => false | truth.1(zz1) => rowok(g, n, r, add(c, 1)) | order.1(z1) => false | order.2(z2) => false

earliercol(g, r, k, x) = case compare(k, 0) of order.0(z0) => let j = sub(k, 1) in case compare(get(get(g, r), j), x) of order.0(z0) => earliercol(g, r, j, x) | order.1(z1) => false | order.2(z2) => earliercol(g, r, j, x) | order.1(z1) => true | order.2(z2) => let j = sub(k, 1) in case compare(get(get(g, r), j), x) of order.0(z0) => earliercol(g, r, j, x) | order.1(z1) => false | order.2(z2) => earliercol(g, r, j, x)

earlierrow(g, k, c, x) = case compare(k, 0) of order.0(z0) => let j = sub(k, 1) in case compare(get(get(g, j), c), x) of order.0(z0) => earlierrow(g, j, c, x) | order.1(z1) => false | order.2(z2) => earlierrow(g, j, c, x) | order.1(z1) => true | order.2(z2) => let j = sub(k, 1) in case compare(get(get(g, j), c), x) of order.0(z0) => earlierrow(g, j, c, x) | order.1(z1) => false | order.2(z2) => earlierrow(g, j, c, x)

fresh(c, a, p) = case p of list.0(zz0) => true | list.1(pt) => let u = get(pt, 0) in case compare(get(u, 0), c) of order.0(z0) => case compare(get(u, 1), a) of order.0(z0) => fresh(c, a, get(pt, 1)) | order.1(z1) => false | order.2(z2) => fresh(c, a, get(pt, 1)) | order.1(z1) => false | order.2(z2) => case compare(get(u, 1), a) of order.0(z0) => fresh(c, a, get(pt, 1)) | order.1(z1) => false | order.2(z2) => fresh(c, a, get(pt, 1))

gen(g, n, r, p, acc) = case compare(r, n) of order.0(z0) => scan(g, n, r, 0, p, acc) | order.1(z1) => list.1((p, acc)) | order.2(z2) => scan(g, n, r, 0, p, acc)

scan(g, n, r, c, p, acc) = case compare(c, n) of order.0(z0) => let a = get(get(g, r), c) in let nextacc = case fresh(c, a, p) of truth.0(zz0) => acc | truth.1(zz1) => gen(g, n, add(r, 1), list.1(((c, a), p)), acc) in scan(g, n, r, add(c, 1), p, nextacc) | order.1(z1) => acc | order.2(z2) => let a = get(get(g, r), c) in let nextacc = case fresh(c, a, p) of truth.0(zz0) => acc | truth.1(zz1) => gen(g, n, add(r, 1), list.1(((c, a), p)), acc) in scan(g, n, r, add(c, 1), p, nextacc)

groups(g, n, k, acc) = case compare(k, 0) of order.0(z0) => let c = sub(k, 1) in let ps = gen(g, n, 1, list.1(((c, get(get(g, 0), c)), nil)), nil) in groups(g, n, c, list.1((ps, acc))) | order.1(z1) => acc | order.2(z2) => let c = sub(k, 1) in let ps = gen(g, n, 1, list.1(((c, get(get(g, 0), c)), nil)), nil) in groups(g, n, c, list.1((ps, acc)))

disjoint(p, q) = case p of list.0(zz0) => true | list.1(pt) => case q of list.0(zz0) => false | list.1(qt) => case compare(get(get(pt, 0), 0), get(get(qt, 0), 0)) of order.0(z0) => disjoint(get(pt, 1), get(qt, 1)) | order.1(z1) => false | order.2(z2) => disjoint(get(pt, 1), get(qt, 1))

allfree(p, ch) = case ch of list.0(zz0) => true | list.1(ct) => case disjoint(p, get(ct, 0)) of truth.0(zz0) => false | truth.1(zz1) => allfree(p, get(ct, 1))

cover(gs, ch) = case gs of list.0(zz0) => option.1(ch) | list.1(gt) => trygroup(get(gt, 0), get(gt, 1), ch)

trygroup(ps, rest, ch) = case ps of list.0(zz0) => none | list.1(pt) => let p = get(pt, 0) in case allfree(p, ch) of truth.0(zz0) => trygroup(get(pt, 1), rest, ch) | truth.1(zz1) => let r = cover(rest, list.1((p, ch))) in case r of option.0(no) => trygroup(get(pt, 1), rest, ch) | option.1(yes) => r

```
