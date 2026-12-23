# Coverage (fixed 200 marker panel)
Each cell is (total / first visit / later visit / enclosing context). Context is written logical context, not a verified physical pending-frame record.

| Row | Before quote | Full hold | Commit |
|---|---:|---:|---:|
| add.natural | 3/2/1/3 | 3/2/1/3 | 3/2/1/3 |
| add.wrong-kind | 3/3/0/3 | 3/3/0/3 | 3/3/0/3 |
| call.ordinary | 3/2/1/3 | 3/2/1/3 | 3/2/1/3 |
| case.form | 3/3/0/3 | 3/3/0/3 | 3/3/0/3 |
| compare.different-width | 3/2/1/3 | 3/2/1/3 | 3/2/1/3 |
| compare.same-width | 3/2/1/3 | 3/2/1/3 | 3/2/1/3 |
| compare.wrong-kind | 3/3/0/3 | 3/3/0/3 | 3/3/0/3 |
| get.inside | 3/3/0/3 | 3/3/0/3 | 3/3/0/3 |
| get.outside | 3/3/0/3 | 3/3/0/3 | 3/3/0/3 |
| get.wrong-kind | 3/3/0/3 | 3/3/0/3 | 3/3/0/3 |
| length.tuple | 3/3/0/3 | 3/3/0/3 | 3/3/0/3 |
| length.wrong-kind | 3/3/0/3 | 3/3/0/3 | 3/3/0/3 |
| literal.read | 3/2/1/3 | 3/2/1/3 | 3/2/1/3 |
| local.read | 16/5/11/16 | 9/5/4/9 | 6/5/1/6 |
| sub.natural | 3/2/1/3 | 3/2/1/3 | 3/2/1/3 |
| sub.wrong-kind | 3/3/0/3 | 3/3/0/3 | 3/3/0/3 |
| top.entry | 19/19/0/0 | 3/3/0/0 | 3/3/0/0 |
| tuple.form | 3/3/0/3 | 3/3/0/3 | 3/3/0/3 |

Special places, count per phase (before quote / hold / commit):

- subject: 1/1/1
- jump-ready: 2/2/2
- after-replacement: 11/4/2
- last-arg: 1/1/1
- first: 19/3/3
- last: 1/1/1
- Callee while caller choice subject open: 0/0/0; absent in all chosen source donors. No synthetic program added.
- No later visit in donor tape for: add.wrong-kind, case.form, compare.wrong-kind, get.inside, get.outside, get.wrong-kind, length.tuple, length.wrong-kind, sub.wrong-kind, top.entry, tuple.form.
- Top entry alone has no enclosing context and cannot visit later.
