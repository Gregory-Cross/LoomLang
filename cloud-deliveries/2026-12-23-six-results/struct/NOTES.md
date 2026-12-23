# Queue, heap, map and set with prices (0427): review

Verdict: **PASS WITH NITS**. PROPOSED corrections in `fix.patch` (PROOFS.md 5 places, REPORT.md 1, structures.py 1; it applies to the delivered files). No program, answer, price or checker was found wrong.
A correction changes delivered files, so OUTPUT_BINDINGS.json needs new hashes or an erratum.

## The claim
- SOURCE, theirs (REPORT.md:2): "Four immutable representations, updates/queries and E3 invariant checkers delivered; model proof and tests bounded to finite canonical/accepted input. No installed runtime claim."
- INFERENCE, mine: for natural keys and structures that satisfy their invariant, the programs for a two-list queue, a leftist heap, and an AVL map and set without deletion give the right answers and keep the invariant; the four checkers return 1 exactly on the structures with the invariant; the number of paid events is linear in the elements reversed (queue), at most logarithmic (heap, map, set), linear (checkers), with a very loose explicit constant.
- Not larger than what is shown. PARTIAL is honest: 24 of 135 evaluator rows were finished and this is stated (REPORT.md:22).
- INFERENCE: nothing is new as data structure or as analysis. Usual names: two-list queue in the "front empty implies rear empty" form; leftist heap (rank = length of the right spine); AVL tree with stored heights; amortized count for one line of history; Dijkstra on a path. Useful here: prices of these programs in the E3 table, and checkers written in the language itself.

## Proofs, read on paper
- Correct: queue (line 6), leftist meld and rank bound (7, 18), both AVL rotations with all height cases (8), height bound (19), tariff inequalities (14).
- Hypothesis that does the work: heap, stored rank = true right spine; map, no height moves by more than one per insertion; checkers, both strict bounds handed down (so an order breach deep in a subtree is seen).
- Persistent use: **no false amortized claim**. Lines 17 and 23 (PRICE-DETAIL) limit it to a linear history. INFERENCE: the limit is needed. The version with 1 in front and n behind, popped n times: 185,200 events for n = 100 against 5,812 for one line with as many updates (`bounds.txt`), so quadratic. The heap and map bounds are worst case per operation and hold for persistent use.
- Equal keys: heap keeps both; map replaces the value; set unchanged. Empty structures: all operations defined. Deletion does not exist and is not claimed.
- Nit 1 (line 5): the domain never says that the **key argument** and the entries for `count_list` are naturals. `heap_push((), (7,))`, `map_insert((), (7,), 1)`, `set_add((), ())` answer with a bad structure and no sign of it (their checker then refuses it). On a nonempty structure the answer is none. `count_list((4,()), (4,(),1,(),()))` puts a none into a map as value and `map_ok` still says 1, rightly, since values are free.
- Nit 2 (line 8): the induction needs that a height never falls by more than one; the text gives only "at most one greater". True and short: every case returns the old height or one more.
- Nit 3 (line 18): "2n+2 (nonempty and empty subtree calls)" does not count the activations of `heap_ok` and `heap_child_ok`, which are up to 3n+1. The bound stays true because 20000 is far above the 123 and 21 events they need.
- Nit 4 (line 20): the `count_list` bound needs an empty starting map. The program takes any map as second argument; with a map of m entries the logarithm is of n+m.
- Nit 5 (line 20): "O(n log n)" is right for paid events, not for W. Comparisons pay for key widths, so W is of order n log^2 n. INFERENCE from the compare row, about log n comparisons of width about log n for most keys. Measured W/(n log n) still rises: 861, 881, 899 at n = 1000, 4000, 16000, events/(n log n) stays at 153.

## The checkers as certificates (`certs.py`, `certs.txt`)
Compared with predicates written from the words of PROOFS.md (`certs_pred.py`), both directions.

| Part | values | wrong accepted | right refused |
|---|---|---|---|
| A: every value of at most 7 nodes, numbers 0 and 1, tuples of 0 to 6 fields, each checker | 4 × 11,973 | 0 | 0 |
| B: nodes over pools of good and bad children, keys 0..4, false ranks and heights, equal keys, order broken at depth two | 65,920 heap, 101,715 map, 6,015 set, 441 queue | 0 | 0 |
| C: one place changed in valid structures of up to 39 updates, keys up to 70 bits | 4 × 6,500 | 0 | 0 |

- **No wrong structure accepted, no right one refused.** INFERENCE beyond these sizes: each checker tests the exact arity before it reads a field, compares each key with itself (none for a tuple), and passes strict bounds down; induction on the structure gives soundness and completeness for all finite values made of naturals and tuples. Choice cases as contents: NOT RUN.
- Fourteen wrong structures on the evaluator of main, all refused with my value and price, for example `map_ok` on key 6 deep on the left of 5 (0), an equal key deep (0), `heap_ok` with key 2 two levels under 3 (0), a list ending in 3 (none).
- Fault seen: canonical test, heap order, lower bound and set values removed in turn give 5,108 + 209 + 1,478, 916 + 497, 4,477 + 250 and 10 + 1,016 wrong acceptances (`certsf.txt`).
- An operation does not check: `queue_pop(((),(1,())))` says "empty", `heap_pop` of an unordered heap returns a key that is not the least. Stated in PROOFS.md as outside the domain.

## Operations (`ops.py`, `ops.txt`)
240 seeded sequences of 60 steps (seed 427427) against Python lists, dicts and sets, any older version as start in a fifth of the steps, keys up to 300 bits, tuples as values: 0 wrong in contents, invariant, lookups, and all older versions reread at the end. A wrong child in one rotation gives 814 wrong inserts of 2,643 (`opsf.txt`). The contributor's 2,000 sequences use the newest version only.

## Runs (`runs.py`, `runs.txt`)
`m.py` is an own reader of the program JSON with prices from EDITION.md E3-b, and an own builder of starts.
- My reader, all rows: prices.csv 10,044, examples.csv 33, plain.csv 107 (two prices each): 0 differ in W, C, events.
- Evaluator of main: the 18 PROGRAMS as delivered, 18 equal (grant = price); a draw of 52 rows (seed 20261223427), 52 equal in answer, W, C, events; the 24 rows of native.jsonl, 24 equal in answer, W, C, events.
- Record digests: 0 of 24 equal although my input is byte for byte theirs (24 of 24 input digests). Their image was the older one of 0302, whose records also have other lengths. So digests are not comparable; answers and prices are. The old image was not run here.
- The other 111 scheduled rows as such: NOT RUN; their prices are in prices.csv, reproduced in my reader for sizes and operations it has.
- Refusal of the first smoke start (analysis as operand): same message today. R1 start: 86, 10, 25 as reported.
- All 87 bound files have the stated hashes. Fault seen: one literal changed in `heap_push` breaks its rows.

## Prices and bounds (`bounds.py`, `bounds.txt`)
- The tables are measured sizes; the bounds in PROOFS.md are for all sizes and count key widths through B. Read as INFERENCE: proved, given nits 3 and 4. Tried at unmeasured shapes: thinnest AVL trees to height 18, two full heaps with interlaced keys, both spines long, keys of up to 1000 bits, rear lists of 4000: 0 of 604 runs break them. With 100 in place of 20,000, 24 runs do (`boundsf.txt`).
- They are weak: at least 184 times the events and 43,688 times W on these runs.
- PROPOSED, sharper: count the dearest path instead of all branches. Events per activation: map_insert 371, map_get 19, map_check 223, set_values 29, heap_meld 91, heap_ok 123, heap_child_ok 21, reverse_into 18, list_ok 22. 0 of 604 runs break this in W, C or events; map_get, meld and the lists come within 14 percent in events. With half of it, most families break.
- PROPOSED, exact queue prices (W, C, events), v pushed, x popped, n behind, s the sum of the widths behind; 1,600 random checks, 0 wrong:
  push with nonempty front 91 + bits(v), 12, 29; push on empty 222 + 2 bits(v), 25, 59; pop with two or more in front 151 + bits(x), 18, 40; pop with one in front 210 + bits(x) + 72 n + s, 22 + 9 n, 52 + 18 n.
- Counting distinct ascending keys: they leave the crossover between 64 and 128 open. For n = 60..128 the map is cheaper in W from 80, in C from 81, in events from 74, and stays so.
- Nit 6 (structures.py:134): the price of `sub` is wrong, a+b+m+4p+2m; the edition has a+b+a+4p+2(m+1). No program uses `sub` (SOURCE: only add and compare occur in the 18 files), so no figure changes.

## Not verified
The old image; INPUT_BINDINGS.json against the repository; other AVL insertion orders at large n; physical memory; the contributor's check scripts (not run, by rule).

Repeat: `python3 runs.py DELIVERY EVALUATOR` (60 s), `certs.py` the same (50 s), `ops.py` the same (4 s), `bounds.py DELIVERY` (30 s); add `fault` for the planted faults.
