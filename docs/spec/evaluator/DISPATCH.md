# Kind dispatch for the evaluator primitives

**PROPOSED · Rule.** A primitive occurrence names no kind: the evaluator has no sorts (DESIGN §16.2, proposed). For each primitive name below, the row that applies is fixed by the kinds of the obtained operands. Each name's rows are exclusive and exhaustive over operands that have an argument contribution under the trial's descriptor. An operand without a contribution makes the profile absent for that operation before execution.

| Primitive | Obtained operands | Rows |
|---|---|---|
| get | a tuple and a natural | [GET.md](GET.md): out of range or in range |
| get | a tuple and any other operand | [GET.md](GET.md): wrong kind |
| get | a bytes value and any operand | [BYTE-GET.md](BYTE-GET.md) |
| get | any other first operand | [GET.md](GET.md): wrong kind |
| length | a tuple | [LENGTH.md](LENGTH.md): tuple |
| length | a bytes value | [BYTE-LENGTH.md](BYTE-LENGTH.md) |
| length | any other operand | [LENGTH.md](LENGTH.md): wrong kind |
| concat | two bytes values | [CONCAT.md](CONCAT.md): two bytes values |
| concat | any other pair | [CONCAT.md](CONCAT.md): wrong kind |

**SOURCE / PROPOSED · Entry and literal kinds.** Top entry and a literal read take no operand, and [ENTRY.md](ENTRY.md) and [LITERAL.md](LITERAL.md) are written for a natural. Under `b12-pair` the owner chose that the admitted input and a written literal may also be a bytes value; the same pages and prices apply, as the [import register](IMPORTS.md) states for batch 12.

| Event | Kind of the value | Rows |
|---|---|---|
| top entry | an admitted natural | [ENTRY.md](ENTRY.md) |
| top entry | an admitted bytes value | [ENTRY.md](ENTRY.md), widened at the same price: the binding constructs nothing and reads no octet |
| literal read | a written natural | [LITERAL.md](LITERAL.md) |
| literal read | a written bytes value, B[…] | [LITERAL.md](LITERAL.md), widened at the same price: it selects the literal's pooled node, which admission places in the starting pool with its validated length |

**PROPOSED · Scope.** The arithmetic, shift and bitwise primitives keep their kind dispatch on their own pages until a later batch moves it here. A new kind for an existing name adds rows here and leaves the existing row pages unchanged.
