# Three starts to keep

At most four were asked for. **Three are enough**: a fourth found nothing that these don't. They are in [kept/](kept), with their digests, and `python3 -B kept/kept.py TREE NEW_FOLDER` runs them (PASS here, 6 runs).

What "no test of the set tries" means here: I measured every document of edition 4's set (843, from its stored records) and every small start of 0606 with [tools/shows.py](tools/shows.py) ([results/shows.txt](results/shows.txt)). Then I planted a fault for each gap in the C text and ran **the whole set** as compiled programs.

| Start | Size, record | Beyond the set | Planted fault that it sees |
|---|---|---|---|
| `p03-1001digit`: 1 + 2 + … + 10^1000 by the formula | 1.9 KB, 72 KB | a product of 3,322 by 3,322 binary digits, a shift of 6,644; the set stops at 300 | the carries of a column of a product are counted in four bits |
| `p10-small1`: least solution of a Pell equation | 45 KB, 1.1 MB | 16 parameters of one definition (set: 2), 1,297 sites, 657 in one definition (set: 187) | the number of a parameter is kept in three bits; the site of a call in one byte |
| `sort-4-drop`: a sorting network with one comparator missing | 12 KB, 6.3 MB | 285 activations (141), 17 definitions (4) | activations are counted in one byte; the site of a call in one byte |

SOURCE, [results/kept-set.txt](results/kept-set.txt), [results/kept-each.txt](results/kept-each.txt), made by [tools/set_compiled.py](tools/set_compiled.py):

- No fault: set 1,309 match, 6 incomplete, 365 refused, 6 without an image. That is exactly half of what INSTALL.md expects of `a4_set.py` for both build modes. The three starts match.
- **All four faults at once: the set gives the same four numbers, and no document differs.** Each of the three starts differs.
- Each fault alone is seen by the starts in the table and by no other of them.

**Not taken:** `proth-17`, `sieve-30` and `binary-4-sat`, three of 0606's own six, see none of the four faults. `p12-small1` has 53 definitions, but the only fault it sees (the site in one byte) the other two see as well, and it is 85 KB. `p03-small2` shows nothing that the set doesn't show.

INFERENCE: other tests of `compiler/m2/development` reach some of these places: `a1_hand` has a start with 12 parameters, `a1_compared` one with 435 sites, `a4_ends` a product of 66,000 digits. So the three starts close gaps of the *set*, which is what a stranger runs, not all of them gaps of the project.
