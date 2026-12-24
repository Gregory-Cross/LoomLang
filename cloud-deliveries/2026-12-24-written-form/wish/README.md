# Three programs as I would like to write them

Written on 2026-12-24 with a text editor only, **before** `dot/0622-a-shorter-way-to-write` was opened (this commit is older than the first look). No tool reads them yet. I had read `docs/start`, the shelf, and the unfrozen pages of edition 4, so the wishes aren't free of what Loom can do.

| File | What |
|---|---|
| [sum.loom](sum.loom) | 1 + 2 + … + n |
| [check.loom](check.loom) | a check with three guards |
| [table.loom](table.loom) | program 14 of the shelf (209 lines of JSON) |

What I took for granted while writing, PROPOSED:

- Expressions nest. A name is written only where a person has something to say with it.
- Numbers, `<a, b>` and `list.1(x)` stand where they are used. Nobody writes a pool.
- A guard is a line of its own: `if … then …`, and the next line is the rest.
- A comparison is written with its sign, and `*` is a sign too (edition 4).
- A definition by rules is written as several equations with the same name on the left.
- Input and allowances aren't in the program.

Doubts I had while writing: `yes = truth.1` is a definition without parameters, which Loom refuses (a call has at least one argument), so it would be a name for a constant. And `list.0` is short for `list.0(<>)`.
