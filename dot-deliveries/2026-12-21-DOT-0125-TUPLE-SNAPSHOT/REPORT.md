# DOT-0125 · Tuple snapshots and cross-store equality

**Verdict: PASS for the bounded synthetic check. Compiler execution: NOT RUN.**
Both 36-cell matrices agreed with immutable-tree content, the original tuple
survived every caller-array mutation in both independent models, and all nine
planted mutants differed as predicted. No source change is proposed by this
verdict. This is author evidence, not independent review or installation.

## Source reading

**SOURCE.** At `928720a550f0a51cc93b88a417163b16562f5a94`, the Milestone B
value carrier includes mathematical naturals, tuples and the ordinary builtin
`option.none`. Tuple width, order and every position matter; the empty tuple
and builtin none are distinct (`compiler/VALUES.md` 11–19). A missing field
(wrong kind, negative index, or index at/beyond width) returns the same bare
builtin value obtained for an actual stored none (`compiler/src/value.ml`
51–56, `compiler/src/value.mli` 12–17). At the host boundary, the latter is
an in-range value, not a different absence tag. Width supplies the distinction.

**SOURCE.** `value.ml` 88–114: `Make ()` starts a new table with the
already-defined builtin numbered 0; its initial inventory is one without a
tuple or natural construction. For a tuple, `Array.copy` is taken before
`intern` sees the supplied fields. The candidate number is the current table
length. A lookup hit returns the stored representative and adds nothing; a
miss adds the candidate (guarded by `max_int`). The key table uses the same
`equal` as direct comparisons. This is a shallow copy of the ordered field
slots, not a deep copy of children. The exposed scoped signatures place
children in the constructing store and leave `equal` able to compare different
stores (`value.mli` 1–3, 16–17, 26–40); `VALUES.md` 26–40 marks inventory
as host verification, not a Loom observation.

**SOURCE.** `value.ml` 58–86: `equal` owns a fresh visited set. After a
possible same-node shortcut and cached-fingerprint rejection, different kinds
fail, two none values advance, and naturals use `Natural.compare`. For
two tuples, width is checked before consulting the visited set. An unseen
pair `(left_number,right_number)` schedules the two field arrays at index 0.
On progress from index `i`, the pending continuation retains `i+1`
while the children at `i` are compared. Exhausting one pair resumes the
rest; exhausting the pending list returns true. Visiting a prior pair skips
re-expansion, not the rest of the pending obligations. A number pair is a
key within one comparison with one store on each side, not an equality
certificate or a key reusable across comparisons (`VALUES.md` 43–52).

**INFERENCE.** With finite immutable children, a tuple formed from already
obtained same-store values cannot be its own descendant. Within a traversal
each side's local number therefore denotes one fixed node; the fresh candidate
also cannot shadow a stored number. On two parents sharing a child twice, the
first visit schedules the child contents and the second occurrence can safely
skip expansion of that *pair* after those comparisons. Width and written
positions still matter. Unilateral memoization would confuse a second child
pair with a different counterpart. The checks assume mathematical natural
equality for 0 and 1 and abstract away the cached-fingerprint shortcut and
table routing. They do not reproduce those mechanisms.

## Existing public fixture coverage, by ID

**SOURCE.** The static audit joined 112 unique case IDs to 112 unique expected
IDs, all at the same row index, through `compiler/fixtures/values/{cases,expected}.tsv`.
The ordered map and operation census are in `SOURCE_FIXTURE_IDS.json`.
Examples below refer to the same line numbers in both tables.

| Coverage already specified by the rows | Locations and recorded expectation |
|---|---|
| Snapshot primitives | 89 `snapshot.natural`, 90 `snapshot.nested`, 91 `snapshot.hash-collision`: all expect `true` in the declared snapshot operation. The rows declare operand pairs, not a four-phase reused two-slot history. |
| Repeated child/position | 15–16 `hash.repeated`, `encoding.repeated` are declared repeated-child rows; 25 `equal.separate-nested` expects true for a `dup` construction vs repeated construction; 49 `width.repeated` expects 2; 85 `intern.repeated-child` expects `true 4 4`. |
| Same/equal content written separately, and wrong shortcuts | 21–27 specify two-expression equal cases; 28–40 specify inequalities; 111–112 specify shared chains with true and false expectations. These are existing candidate cross-store cases, but the TSVs do not identify which invocations allocate separate stores or expose the insertion histories. Source API support is clear; the runner's actual allocation is NOT RUN and not inferred. |
| Bare none and order | 29 `different.empty-none` expects false; 31 `different.tuple-width` and 33 `different.tuple-order` expect false; 56–61 include stored none, empty, at width, negative and wrong kind; 86 `intern.different-order` expects `false 4 5`. |

**INFERENCE.** These tables provide public expectations, not executed
evidence. No row, fixture runner, or shared-chain construction was executed.
No fingerprint operations or collision-labelled control outcomes were
re-derived. References outside the five input paths were not followed.

## Synthetic stores and full matrices

**PROPOSED fixture, executed in the Python model.** A interns 0, 1, `[]`,
`[none]`, `[0,1]`; B interns 1, 0, the unrelated `[1]`, `[]`,
`[none]`, `[0,1]`. Both already contain none (#0). These are two separate
inventories, not two views of one. Each builds its original pair from the
caller array it will reuse.

| Content | none | 0 | 1 | [] | [none] | [0,1] |
|---|---:|---:|---:|---:|---:|---:|
| A number | 0 | 1 | 2 | 3 | 4 | 5 |
| B number | 0 | 2 | 1 | 4 | 5 | 6 |

For the order shown above, rows are the first store and columns the second.
`1` means content-equal. Each matrix has 6 true and 30 false.

```text
A → B        B → A
100000       100000
010000       010000
001000       001000
000100       000100
000010       000010
000001       000001
```

**INFERENCE, checked.** All five non-builtin diagonal matches have different
numbers. Four off-diagonal numbered matches have different contents: A 0 vs
B 1 at #1, A 1 vs B 0 at #2, A `[none]` vs B `[]` at #4, and A
`[0,1]` vs B `[none]` at #5. Reverse comparisons give the same answers.
Outside the six-value catalog, A `[]` and B's extra `[1]` also share #3
but differ in both directions. Thus comparing numbers as equality can give
both a false positive and a false negative; neither needs a large tuple.

## Reused array, repeated positions and counts

**INFERENCE, checked.** Counts below include the initial builtin. Each
mutation itself has zero effect on inventory. At every mutation the checker
reads *all* earlier tuples before and after making the next tuple. The count,
input slots, alias names, tuple content/width and field result contents and
numbers are in `SNAPSHOTS.json`. Aliases to restored contents are also
reread at the end.

| Input slots at attempt | A count before→after; result # | B count before→after; result # |
|---|---|---|
| Original `[0,1]` | 5→6; #5 | 6→7; #6 |
| Swap to `[1,0]` | 6→7; #6 | 7→8; #7 |
| Repeat to `[0,0]` | 7→8; #7 | 8→9; #8 |
| Restore `[0,1]` | 8→8; #5, hit | 9→9; #6, hit |
| Shared depth-two tuple | 8→9; #8 | 9→10; #9 |
| Split depth-two tuple | not selected | 10→11; #10 |

| Earlier tuple (including its repeated positions) | Width | field(-1) | field(0) | field(1) | field(2) |
|---|---:|---|---|---|---|
| `[]` | 0 | none | none | none | none |
| `[none]` | 1 | none | none | none | none |
| B extra `[1]` | 1 | none | 1 | none | none |
| `[0,1]` (including restored alias) | 2 | none | 0 | 1 | none |
| `[1,0]` | 2 | none | 1 | 0 | none |
| `[0,0]` | 2 | none | 0 | 0 | none |
| `[[0,1],[0,1]]` | 2 | none | [0,1] | [0,1] | none |
| B split `[[0,1],[1,0]]` | 2 | none | [0,1] | [1,0] | none |

The smallest mutation symptom is a first-field reread after the swap,
**before** reconstruction: `pair_01.field(0)` remains 0, but gives 1 in
the retaining-array model. Empty and singleton-none still differ despite
identical field vectors (different widths and different content equality).
In A the two shared-root fields name the same local child #5. B obtains its
second child from its independent restored-pair lookup and both fields name
B's #6. The cross-store roots (A #8 and B #9) compare true both ways; each
trace schedules the outer pair and the first ordered child pair, compares
both naturals, then sees the child pair as visited at outer position 1. The
split control compares false both ways: that second left child requires
comparison to a different right child (A #5 to B #7), not reuse of the
earlier pair (A #5 to B #6). These observations concern mathematical
contents and *synthetic* local labels, not runtime identity.

## Planted mutants and measured scope

**INFERENCE, checked.** These are differences from the independent tree
oracle, not runtime findings about the pinned compiler. Comparison order is
fields in -1/0/1/2 order, then count/returned-number and shape checks on a
construction. Model variants stop at the first difference in the selected
test sequence (ordered matrix prefix or nested controls for the comparison
mutants).

| Variant | First differing observation | Oracle → variant |
|---|---|---|
| Retain caller array | A swap, before intern, original field 0 | 0 → 1 |
| Sort fields | A swapped result field 0 | 1 → 0 |
| Remove repeated fields | A repeated result field 1 | 0 → none |
| Equate local numbers across stores | A 0 versus B 0, matrix cell 8 | true → false |
| Accept same number as proof | A 0 versus B 1, matrix cell 9 | false → true |
| Count a reuse hit as a new node | A restored-pair count | 8 → 9 |
| Collapse the empty tuple into none | A empty-tuple count | 4 → 3 |
| Wrap negative index | A original pair, field -1 | none → 1 |
| Memoize the left number alone | A shared root versus B split root | false → true |

Baseline: 78 cross-store requests (72 matrix cells + 6 auxiliary); 16 complete
snapshot events; 420 field results. A: 9 attempts, 8 misses, 1 hit, final 9.
B: 11 attempts, 10 misses, 1 hit, final 11. Across baseline and all mutants,
98 of the 128 allowed cross-store requests were used; maximum 11/32
construction attempts in any one store and maximum 2/4 tuple layers
(3 nodes from root to leaf counting the leaves). No check hit a cap. Local
candidate comparisons in the model were 42 in A and 62 in B on the baseline;
these are model-loop counts, not measurements of source lookup work.
Tools, exact replay commands, digests and UTC runs are recorded in `RUN.log`.
`PREDICTIONS.md` was written before running checks. A separate author script
checked the recorded bytes against a literal content/count derivation without
rerunning the store model.

**PROPOSED next check, not done.** If a later task permits original
runtime tests, port only the mismatched-number matrix and the swap-before-
reconstruction observation first. Require the two independent store histories
to be explicit, assert width separately from field-0 none, and retain the
counter-pair for a visited-key change. Nothing here evaluates runtime host
identity, table cost, deep chains, evaluator meters, compiler version
interoperability, or implementation performance. Native/compiler/fixture
execution, unlisted paths and independent review: NOT RUN.
