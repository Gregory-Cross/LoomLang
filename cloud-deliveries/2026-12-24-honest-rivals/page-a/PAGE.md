<!-- PROPOSED. The page of dot 0599, mended. Every price is that of a start document in starts/. -->
# When do the new operations of edition 4 pay?

*Work and construction* are the two prices of a run. The size here is 32: numbers up to 32, or rows of 32 binary digits. Beside each program for edition 4 stands the best one for edition 3 that we could write, with the same input. Run any of them with `python3 docs/start/stream-loop.py ../loom-linux FILE`.

| Job | Edition 4 | Edition 3, same input | Edition 3, input in another shape |
|---|---:|---:|---:|
| Decimal digits of 4393 | [706/63](starts/digits-4.json) | [2695/231](starts/digits-3.json) | [246/66](starts/digits-3-chain.json), number as a chain of its binary digits |
| 3^32 modulo 17 | [1949/132](starts/power-4.json) | [9435/709](starts/power-3.json) | [1695/182](starts/power-3-chain.json), three chains |
| Read digit 16 of a row and set it to 1 | [444/69](starts/set-4.json) | [9728/914](starts/set-3.json) | [65/3](starts/set-3-tree.json), the row as a tree |
| Is 31 in the set? | [137/2](starts/member-4.json) | no program found | [18/0](starts/member-3.json), a tuple of 0 and 1 |

**The rule behind it: choose the shape first.** The new operations pay when a number comes as one number and must leave as one. Then `divmod`, `mul` and the shifts take one step where edition 3 needs many. If you may choose the shape, a chain of cases or a tree is often cheaper, and edition 3 has them too: a rule takes a case apart for nothing.

**Turning one shape into the other isn't free.** To make the chain of 4393 from the number costs 2909 work, more than the whole job. To pack a tuple of 32 digits into one number costs 7026. So a tuple of digits is no reason to use `and` and `or`.

- **Digits, powers.** Take quotient and remainder from one `divmod`. For a power, halve the exponent and square the base.
- **One place in a row.** `and` of the row with `shl(1, i)` tests place i, `or` sets it. Don't pack a row only for that.
- **Is it in the set?** A `get` on a tuple of 0 and 1 answers at once.
- **Is x zero?** `get` at place x of a tuple with one entry costs 2 + bits(x) and gives none unless x is 0. A comparison costs 25 or more. This works in both editions.
- **Which of two rows comes first?** Written as numbers with the first digit highest, one `compare` tells: [176/2](starts/order-3.json). That is edition 3 already.
- **Nothing to gain:** turning a list round, or its largest entry. Counting the 1s of a row one shift at a time is dearer than edition 3 on a tuple.

These are measurements of single inputs, not proofs that no cheaper program exists. If you find one, the table changes.
