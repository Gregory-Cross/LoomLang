# 0335: what I expected before opening the author's checks

INFERENCE, from the decided rule and EDITION.md E3-c, written after reading the patch to `playground/` but before the author's panel, logs and reader notes.

1. Six kinds of paid event form a value and take the next number: tuple, case, add, sub, compare (on two naturals), length (of a tuple). All others (entry, literal, local, call, get, and every wrong kind) take none and keep the name of the value they give.
2. A step refused, or stopped before its quote or under the hold, takes no number. A step stopped after its commit does.
3. A computed zero is `["formed",k]`, also when the document has a zero.
4. The empty tuple in the payload of `order` has the name of the rooted empty tuple, or `["builtin","empty-tuple"]`.
5. The comparison must fail for: a number too high or too low, equal values sharing a number, a swapped order of slots with equal contents, a number taken by a refused step, a name given to a `get`, and a record that still has `interned`.
6. The comparison before the patch saw an equal value only as "was there already". It never compared names. So a stronger check is expected, not only an equal one; anything it compared before must still be compared.
7. The page must refuse labels other than K0 and H0 with exit-2-like tool error, on both E3 profiles. I expect it does not yet.
8. The page shows new words where it said "an equal value already existed". No text of the page may still say that equal contents share one entry.
9. `build_reference.py` stops at the first start that ends with exit 2 (`check=True`). I expect it is unchanged.
