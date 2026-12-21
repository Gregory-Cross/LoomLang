# 0121 arithmetic charge: correct the deficit encoding control

**SOURCE (this packet's check).** The independent integer oracle and the source-predicate model agreed on all 480 labelled boundary rows. The bounded width study checked 2,048 ordered arithmetic cases and 400 construction-deficit projections; all 14 individual model faults were caught at their predicted checks. The first stop in each of three two-event controls left the first event's debit and prefix intact. **NOT RUN:** the C adapter, reference captures, native builds, the repository's Python harness, the compiler, review and installation. The verdict is for the bounded author desk evidence only. This run corrects one negative and does not establish provenance for a separate earlier check.

## Source boundaries

The five applicable source paths at public LoomLang commit `928720a550f0a51cc93b88a417163b16562f5a94` and the original public packet files are bound in [`../INPUT_BINDINGS.json`](../INPUT_BINDINGS.json). In the locations below, N is `compiler/m2/runtime/a1_nat.c`, H is `compiler/m2/runtime/a1_nat.h`, C is `compiler/m2/development/a1_charge.c`, and P is `compiler/m2/development/a1_charge.py`.

| Label | Location | What it establishes |
|---|---|---|
| SOURCE | H:5–10; N:7–27 | The quote holds a,b,m,p,R,T,w,lo,hi,interval. The guard excludes zero widths and an excessive size_t-envelope value. This packet uses small valid widths and the unplanted arithmetic path; the A4 branch at N:13–15 is not assumed. |
| SOURCE | P:11–20; C:9–25 | Python obtains a,b by converting both operand texts to integers, then passes those widths, the work grant and both payload strings to C. C quotes using a,b before opening the payload: only if work >= q.w does it parse the two naturals, recompute and check their widths, then size the result. Thus “no payload parse” is the C gate, not a statement that the Python caller never sees or converts the operands. |
| SOURCE | C:6–8,14–25; N:49–73 | The six printed fields are `W lo hi interval size reads`. Below funding, size=0 and reads=0 are initialized sentinels; zero is **not** a natural's measured bit width. Once funded, the per-index scan calls back once for a present bit of each operand, with zero padding but no padding callbacks on the unplanted path. The adapter callback counts only; it does not check bit identities. P:20 requires exactly a+b or zero, as applicable. |
| SOURCE | P:21–40 | On work refusal, possible widths and the construction-deficit image come solely from quote endpoints/flag and C. The witness names the concrete operands and contains a symbolic expression, but that expression is not evaluated to pick a single actual width on this branch. Work deficit is W minus the available work. Sub includes phase/primary, pre-grant, requested work and either a singleton requested construction or a symbolic construction request. |
| SOURCE | P:41–59 | Once funded, Python's witness holds work, records the measured size and requests the full pair. A construction shortage releases the work hold without staging. Otherwise it records the full hold and staged natural; a fixture interrupt marks it discarded and releases both holds, or the event commits. Construction allowance and interrupt are not passed to the C adapter. These hold, release, staged value and return fields are Python witness fields, not printed C fields. |
| SOURCE | P:61–93 | `compare` reads previously obtained, hashed reference witnesses in the repository's separate workflow. For a row it adds debit to prior committed totals, subtracts debit from the current balance, and extends the committed prefix only when there is no stop. It checks the prior/latest/prefix fields, final hold, and the stop versus return distinction. We model the comparisons on synthetic data, not capture loading, production I/O, or cleanup. |
| SOURCE | `compiler/m2/OPEN-ITEM.md`:100,169–176 | The prior compiled work has its own PARTIAL standing and evidence limits. This new packet grants no compiled credit or change of standing. |

The operation carrier here is natural numbers with width one for zero. The result is the sum for Add and truncated subtraction for Sub. Nothing here changes the semantic sort or price rules.

## Independent width derivation

**INFERENCE.** Write `B(z)=max(1,bit_length(z))` for a natural. Let `a=B(x), b=B(y), m=max(a,b)`. The work quote derived from N:7–27 is
`p=B(2(a+b+2)), R=m+1` for Add and `R=a` for Sub, with `T=4p` in both cases, hence `W=a+b+R+2(m+1)+T`. The integers here are small enough that the checked C envelope is irrelevant. This is a **work** invoice independent of the **actual** result width D, not a work-hold record.

**INFERENCE.** Width `k` admits every natural in `[L_k,H_k]`, where `L_1=0`, `L_k=2^(k−1)` for `k>1`, and `H_k=2^k−1`. Two integer intervals attain every sum between their endpoint sums and every difference between opposing endpoint differences: successive choices of one operand translate the other operand interval by one, without gaps. Clipping the difference at zero preserves an interval. Therefore the possible Add widths have endpoints `B(L_a+L_b)`, `B(H_a+H_b)`; Sub uses `B(max(0,L_a−H_b))`, `B(max(0,H_a−L_b))`. B is nondecreasing and advances by at most one over successive integers, so the width image fills the interval between those endpoints.

| Operation and widths | Attainable widths | Source representation before applying C |
|---|---|---|
| Add, a=b>1 | Singleton m+1 | Add array [m+1] |
| Other Add | m and m+1 | Add array [m,m+1] |
| Sub, a<b or a=b=1 | Singleton 1 | Raw interval flag 1; normalized set [1] |
| Sub, a=b>1 | 1 through a−1 | Raw flag 1; interval if endpoints differ, else set [1] |
| Sub, a=b+1 | 1 through a | Interval [1,a] |
| Sub, a≥b+2 | a−1 and a | Two-endpoint set [a−1,a], raw flag 0 |

**INFERENCE.** For Add, equal widths above one force one extra output bit; otherwise the least sum has width m and the greatest has width m+1. In Sub's adjacent-width case `L_a−H_b=1`. In the wide-gap case it lies between `2^(a−2)+1` and `2^(a−1)−1`; the greatest difference still has width a. This recovers the C quote's endpoints by extrema independently of its case split. During a funded scan, Add's final carry determines m versus m+1; for Sub, initial width one and the running highest nonzero output bit give the nonnegative width, and a final borrow clips the result to zero. The oracle instead evaluates the integer carrier result and counts digits. The two implementations share the fixed fixtures and normalization schema, not these result-width calculations.

**SOURCE (P:25–39) and INFERENCE.** On a work refusal the construction-deficit map sends `d` to `max(0,d−C)`. Its endpoints are `low=max(0,lo−C)` and `high=max(0,hi−C)`. The minimum is `low`; status is `sufficient` when `high=0`, `short` when `low>0`, otherwise `undetermined`. These are construction-only statuses despite refusal for work. The two-endpoint set and interval are different evidence types even if adjacent endpoints happen to denote the same set. If widths 1 through 4 are possible, an endpoint-only set misses 2 and 3. Sub's raw interval flag is not enough to serialize an interval: after projection, `low=high` yields a singleton `{"set":[low]}` (with a numerical value). Add always uses its array form. The checker never expands a large interval. The finite enumeration groups the 32² cases per op by widths once; it then projects their attained small widths for C=0–7. Every maximum width here is at most 6, so larger C already yields the zero deficit.

## Boundary cases and field reconciliation

**INFERENCE.** For Add(2,1) and Add(3,1), a=2,b=1 gives W=28 and possible widths [2,3]. With grant (27,2), both adapters have the same hypothetical six fields `[28,2,3,0,0,0]` and request their C payload zero times. Both refusal projections have work deficit 1, construction image [0,1], minimum 0 and status undetermined; their witness operand identities still differ. The actual widths 2 and 3 determined the labels D versus D−1 for the two fixtures, but cannot determine either refused construction status. The counterfactual funded states separate: with construction exactly 2, Add(2,1) commits if not interrupted and Add(3,1) refuses construction. No size access occurs in the unfunded models.

**INFERENCE.** For Sub(8,7) the same quote would allow widths 1 through 4, not just 1 and 4. At insufficient work with C=0 the reported width and deficit are each `{"interval":[1,4]}`. For Sub(7,2), width range 1 through 3 and C=3 collapse the deficit to `{"set":[0]}`, although the raw interval flag is still one. These are representation checks as well as integer-set checks.

| First outcome | Adapter/model | Python witness and accounting |
|---|---|---|
| WorkRefusalBeforeSize (Add) / WorkCheck (Sub) | q.w unpaid, size/reads 0, no C payload access | No work/full hold or release field; debit [0,0]; grant and prefix unchanged; range, minimum and certainty as above; interrupt not considered. |
| ConstructionRefusalAfterSize / ConstructionCheck | Work available, actual size D known, a+b reads | Work hold [W,0], requested [W,D], deficit D−C; releases [W,0]; no stage, debit or new prefix. |
| StagedBeforeCommit (both) | Work available and C≥D, a+b reads | Full [W,D] staged and outstanding at the interrupt point; free_at_interrupt subtracts the held pair; release restores the current grant. No debit, returned natural or new prefix; final hold [0,0]. |
| Committed / Commit | Work available and C≥D, a+b reads | Full hold settles to debit [W,D], final balance subtracts it, value returns, and this site's prefix appends once. No explicit release field in this source witness. |

**INFERENCE.** At exact grant (28,3), Add(3,1) stages 4. Without interruption it returns 4, debits [28,3] and settles to [0,0]. With interruption it records free-at-interrupt [0,0] and outstanding [28,3], discards the stage, releases [28,3], settles back at [28,3], and does not append the event. Outstanding is pre-release, not final hold. No source claim about an allocator, terminal transport, or hardware memory follows.

**SOURCE (bounded run).** CHARGES.json contains four extra sequences. All start with funded Add(2,1), W=28,D=2, and then sequence Sub(8,7), W=41,D=1, at the following current grants. Predecessor debit [28,2] and the single-site prefix are retained at all three stops.

| Control | Second grant | Second outcome | Second release | Total committed | Final balance | Committed prefix |
|---|---|---|---|---|---|---|
| Work | (40,2) | WorkCheck | Absent | (28,2) | (40,2) | first |
| Construction | (41,0) | ConstructionCheck | (41,0) | (28,2) | (41,0) | first |
| Interrupt | (41,1) | StagedBeforeCommit | (41,1) | (28,2) | (41,1) | first |
| Commit control | (41,1) | Commit | Absent | (69,3) | (0,0) | first, second |

## Corrected representation control

**SOURCE / INFERENCE.** On work refusal the helper at P:25–39 broadcasts the same width quote but chooses the deficit tag from the projected endpoints, not only the raw interval bit. For `Sub(7,2)` compare the work-unfunded, construction grant 3, interrupt-false row `[6,"Sub","W-1","D",false]`. The interval `[1,3]` projects to `[0,0]`, so the intended serialized deficit is `{"set":[0]}`. The old planted `{"interval":[0]}` had only one endpoint. It could show a rejected different field, not that the exact tag was the discriminator for well-formed evidence. The replacement `{"interval":[0,0]}` is structurally valid as a two-endpoint interval and still wrong as the canonical representation; both forms denote `{0}`. All other normalized fields, including the raw interval flag and possible widths, are equal.

**SOURCE (this desk run).** The unchanged strict comparison refused the corrected mutant at `deficit_image`. The same complete rows were passed to its diagnostic mode, which relaxes only exact Sub `deficit_image` encoding, parses both shapes and compares their full finite member sets. The refusal went away. This mode is not an alternative project contract or a change to the production comparer.

| Case | Exact comparison | Exact encoding disabled for `deficit_image` alone |
|---|---|---|
| Canonical singleton `{"set":[0]}` | Accepted | Accepted |
| Same member set, noncanonical `{"interval":[0,0]}` | Refused at `deficit_image` | Accepted |
| Original distinct interval-interior fault on Sub(8,7), C=0 | Refused first at `possible_widths` | Refused first at `possible_widths` |
| Only the interval-interior fault’s deficit encoding substituted | Refused at `deficit_image` | Refused at `deficit_image` |

The last control keeps every other field exact. `[1,4]` as an interval contains 2 and 3; as a set of endpoints it does not. This rules out accidentally disabling the deficit comparison entirely. The machine-readable records in `MUTATION-RESULTS.json` bind both comparison modes, shape validity, first refusal or acceptance, changed fields and actual member sets. Of the 14 historical fault records, 13 are unchanged and the corrected one changes only the mutant value. The four positive and fixture files retain exact original bytes.

## Bounded execution and limits

**SOURCE (bounded run).** All 480 positions remained labelled: 160 work, 160 construction, 80 staged interrupt and 80 commit, with 320 funded size scans in the main matrix. Thirty-six positions duplicate a numerical grant position already present because width one makes zero and D−1 equal; they are not deduplicated. Among the work refusals, Add construction statuses numbered 32 short, 20 undetermined and 28 sufficient; Sub numbered 34, 16 and 30. The workload also met 50 width groups and 400 projected deficit checks exactly. All 14 faults in MUTATION-RESULTS.json changed a predicted first comparison field, including unauthorized reads, premature stages or debits, interval flattening, missing work release, premature interrupt ordering and altered prior totals. These are mutation controls on the portable model, not edits to the repository or runtime first-detector assertions.

**SOURCE (execution and output).** PREDICTIONS.md and FIXTURES.json precede RUN.log's check. RUN.log records the positive run and byte-for-byte regeneration check using Python standard library only. CHARGES.json rows encode the common expected and source-predicate projections. WIDTH-DOMAINS.json gives every small attained image and witness representation. WITNESS-SAMPLES.json holds selected adapter six-tuples and modeled Python attempt/compare fields, including the distinction between a symbolic request and the measured one. No cap was exceeded. The generation and read-only reruns in this packet also recorded the four representation comparison controls; only `MUTATION-RESULTS.json` was regenerated for charge. There is no process launch or subprocess in the checker; the outer shell time cap and separate public-source acquisition are not executed arithmetic subjects.

**INFERENCE.** Agreement here is between a mathematical model and a manual reconstruction of the indicated bounded source predicates. It does not verify decimal-parser error handling, ABI or capacity limits, actual callback arguments in C, runtime ownership/cleanup, or historical comparison. The instructions below allow a new reader to recreate this packet without executing the repository.

## Historical cross-check provenance

**OPEN.** The previous public 0102 packet states that a separate root cross-check occurred. Its `RUN.log` records generation and read-only replay of the portable author checker, not a distinct command, independently attributed bound and captured output for that asserted run. None of the other files in that sealed public packet provides that missing chain. Treat the claim only as a historical author assertion, not a reproduced or independently verified run. No new root or independent validation is claimed here.
