# The kept test, and the nit on one bucket

SOURCE. Images with OCaml 5.5.2 on Linux. Windows: NOT RUN.

## Which five faults of 15 it didn't see

| Fault | Can it happen by accident? | Now |
|---|---|---|
| 02: no account keeps more than its last entry, the older ones too | yes, by leaving out a condition. **The 13 suites see it**, and they always run beside it | left to the suites |
| 03: every tenth payment stays in memory | yes, any small leak does. No test saw it | **seen.** The long loop has 16,000 turns in place of 4,000: a good evaluator then needs up to 260 KB more than for 400 turns, this one 3,800, the old one 44,000. 2,500 are allowed, as before |
| 07: choices `A` and `a` count as one name | hardly; somebody has to write it on purpose | seen, by the addition of the reader before me |
| 11: the table takes only the first 1,024 sites | yes, a bound that was meant for something else | seen, the same |
| 13: every older profile is called unknown in a refusal | yes, one wrong condition | seen, the same |

I checked these additions by planting the faults anew ([logs/kept.txt](logs/kept.txt)).

**A sixth, found by my drawn starts.** If a site that doesn't exist is silently read as another one, the kept test with all additions, the sealed set of edition 3 and the 13 suites pass. That happens easily: a lookup that gives a default where it should fail. One line more in the test sees it.

The test now takes some 10 to 20 seconds. The patch is `b/patches/*/6-kept.patch`.

## Names that all fall into one bucket

**Mended**, in three lines of `program.ml`: the hash table is a balanced tree (`Map`), which compares names and has no buckets. Patch `5-tree`. Its times are in the table below.

SPEEDTXT

"One bucket": 9,625 sites whose names all have the same place in a hash table of 32,768. Records are the same bytes in every column.
