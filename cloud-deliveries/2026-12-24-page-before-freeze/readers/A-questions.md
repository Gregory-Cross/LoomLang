W and C are what is left when the event is reached. Pool labels are x, y for the operands unless said otherwise. Give exact values.
1. 9 divided by 3: which row, and the pair [work, construction]?
2. 5 divided by 9: row, pair, and the `digit_ranges` of the Stage?
3. `divmod` with the dividend `["formed",4]` (a computed 0) and the divisor `["formed",5]` (a computed 0), five values formed so far: row, pair, `slots`, and the name of the result?
4. `divmod` with the empty tuple as dividend and 0 as divisor: row, pair, result, does the counter of names move?
5. 1 shifted left by 5, W = 8, C = 100: is the stop certified? Give `requested`, `deficits`, S, D, `classification`, `exact_width`, `exact_deficit`, `minimum`.
6. The same with W = 1, C = 6: the same members, and `available`, `power`, `width` of the certificate.
7. 0 shifted left by 2^100, W = 0, C = 0: row, phases, `requested`, `deficits`.
8. 1 shifted right by 5: near or far? The pair, the phases if it commits, and the `route` in its price.
9. 8 shifted right by 1: the pair, `digit_ranges` in SizePass and in Stage.
10. 5 `xor` 5: the pair, both `digit_ranges`, and the name of the result if the pool has a zero and two values were formed before.
11. 8 `and` 7: the pair and both `digit_ranges`.
12. 8 `or` 1: the pair and both `digit_ranges`.
13. `compare` of 4 and 5: `digit_ranges`, `first_difference`, `method`.
14. 2 times 2 with W = 0, C = 0: `requested`, `deficits`, S, D, `minimum`, `classification`.
15. 1 times 0 with W = 0, C = 1: `requested`, `deficits`, S.
16. 2 times 2 with W = 56, C = 2: the phases, `requested`, `deficits`, `holds_reached`, `holds_released`, and does a name get taken?
17. The start orders a stop at `hold` of an event that is refused for construction: what ends the run, what does the projection's `stop` have, and which exit?
18. A stop before the quote of a `mul` whose left operand is a tuple: `phase`, `fragments`, `requested`; is there `primitive`? `pending_loops`? `pending_construction`, if nothing is pending?
19. The pool has an empty tuple under the label "e" that nothing uses. What does a `compare` of two numbers write as its slot?
20. 100 `and` 100 (both width 7), W too small, C = 3: S and D as written, `requested` and `deficits` if w is 9 more than W.
