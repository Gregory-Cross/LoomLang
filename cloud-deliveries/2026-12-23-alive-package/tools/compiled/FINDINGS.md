# What a compiled program must do to stop where the reference stops under L

Compiler read: the scratch copy `three` (profile a4-pair, patches applied). `R/` = compiler/m2/runtime, `M/` = compiler/m2/machine, `D/` = compiler/m2/development. SOURCE = read at that line. RUN = seen in a run below. The rest is INFERENCE or PROPOSED.

**Answer.** The lifetimes of today's runtime are those of table A-b at every check, so no owner has to move. Missing are: two sums (values, open calls), one constant for each written call, one check before the full hold, and the texts of the record.
RUN: a meter of about 30 changed lines, put into the runtime's text in memory, gave the same LiveChecks (site, values, calls, growth, answer) as the second reader's `count.py`, which was written from the page and shares nothing with it. 968 drawn programs ran (82 more were refused by the compiler: rules that may not match), 3,872 runs with L ample, exactly enough, one less and random, 60,939 checks, 0 differences. 1,853 of these runs ended by L; each gave all blocks back and exit 0. 200 runs met the 65th frame first; there only the checks up to it are compared.

## 1. When does each holder let go?

| Owner (A-b) | Today | Against A-b |
|---|---|---|
| operand, field, payload | result gets its owner R/a1_runtime.c:1168, slots :1199, then the operands from the last to the first M/calls.py:547 | same |
| argument at an ordinary call | leaves the caller's cell after the commit M/calls.py:1266-1270, becomes the parameter R/a1_runtime.c:1007-1018 | same |
| argument at a jump | commit, then binders inner first, then parameters from the last M/calls.py:530-534, then the move R/a1_runtime.c:1062-1099 | same |
| subject of an analysis | payload or none is acquired R/a1_analysis.h:165-169, then the subject goes :170, before the arm or else runs | same |
| parameter, also unreadable under rules | after the return's move M/calls.py:550-552; the match takes own owners and leaves the arguments R/a1_rules.h:137-139, :182-184 | same |
| variable of a rule, binder of a branch | after the path's body M/arms.py:324-325; at a jump :282-290 | same, also if nothing reads it |
| binder of a let | bind R/a1_runtime.c:941-953, release after the body M/calls.py:537-541 | same |
| result of the entry | R/a1_runtime.c:881-889, released after the projection M/calls.py:504 | same |
| slot of a formed value | the last owner's release frees the whole tree at once, before the next step R/a1_runtime.c:122-154 | same |
| argument of a call that no rule fits | does not arise: such a program is refused M/choices.py:188-200 | nothing to compare |

- Nowhere earlier or later at a check. SOURCE for the lines, RUN for the sum. Inside one commit and its releases the order can't show, since no check stands there.
- A development image keeps freed blocks to the end (R/a1_runtime.c:94), but `expire` has run, so a count there is right in both modes.
- **Is there a meter to hang on?** No. `live.c` counts owners and blocks acquired and released and bytes of stdout (R/live.c:10-19, :50-54), never sizes, and only the final record is sent (:156-196). `held` is set once, in the walk at close (:103-112).
- The right place is `expire` (R/a1_runtime.c:90-96), the only place where a block ends. The share follows from the header: a natural its `width`, else 1 + `arity` (this gives 2 for a case). Skip pool blocks and PRIVATE ones (a dropped Stage). The width is the construction paid: R/a1_runtime.c:1339 and :1375, R/a4_event.h:189, :233. Add the event's construction at the commit (:1213).
- Pool blocks stand for all that counts 0: input, literals, none, the empty tuple of a comparison (R/a1_order.h:96), the standing zero (install_zero).

## 2. The LiveCheck

Order today for a call (R/a1_runtime.c): arguments checked :1621, work :1623, then `prepare_stop` :1630, where a stop at "hold" acts, then the 65th-frame guard :1631.

| Event | The check goes before | after |
|---|---|---|
| tuple, case | :1445 | both prices :1444 |
| length | :1501 | :1500 |
| comparison | R/a1_order.h:79 | :78 |
| add, sub | :1353, block at :1372 | SizePass :1332, construction :1347 |
| the seven, near and far shr, long division | R/a4_event.h:220, blocks at :226, :229 | size pass and construction :211-218 |
| division by zero or by a longer number | the same :220 | both prices :264 |
| entry | before the commit; no `prepare_stop` runs for it today unless a stop is planned :1630 | work :1623 |
| call that isn't a jump | :1630 | work :1623 |

- PROPOSED: **one place does it all, the head of `prepare_stop`** (:1239). Every row above calls it after its last check and before any block. g = the event's construction, + 1 for the entry, + 1 + kept for a call. A planned "before-quote" also calls it and must be passed over (`e->before`). RUN: this is what the meter does.
- Then L is asked before the "hold" stop, before the frame guard, before the limit of printable width (R/a4_event.h:223), so L wins over all three. RUN: at the 65th frame, L one too small ends as `live`, L enough ends as `stack guard`.
- Nothing of the size of the result is stored before the check. The b+1 digits of a long division are taken before it (R/a4_event.h:270) and given back at :273. If that room is missing, the run is incomplete, exit 3, before L is asked. A host's limit, not a difference in meaning.
- The far shr sends no SizePass (`beyond`, R/a4_event.h:257, R/a1_records.c:521), but takes the same path.

**Refusal under a work hold.** A work hold is not an object: "The work hold is private. The settled pair changes only at commit" (R/a1_runtime.c:1325). So nothing is unwound but the record. The refusal of construction is the pattern:
- `e->state=CONSTRUCTION; return true` (:1347), no commit since only PAID or AFTER commit (:1689), the record of the event is sent (:1663, :1744), the step gives false, the body goes to `stop`, the sweep releases every cell from the last (M/calls.py:1236-1240, :1258), and the projection says the stop.
- Record: holds_reached R/a1_records.c:652-655, holds_released :661, Release fragment :527-530, axis :610-620, phase :633-636, stop :772-777.
- Traps: (a) `STOPPED` asks only for HOST (R/a1_runtime.c:1233), so a new state would go on into the Stage; (b) the record of an unknown state goes on as if paid and reads an empty block. RUN: my first version crashed there; (c) "unreached" of a call by rules is sent only for WORK (:1747) and has the word "WorkCheck" fixed (R/a1_rules.h:84); (d) the name LIVE is taken by a block's state (R/a1.h:32).

## 3. What only the compiler knows

- **Kept places.** Each written call needs one constant: parameters + for each form around it: operands before it, a let's binder in its body, an arm's binder, all variables of the rule's head. 8 lines over the tree. RUN: equal to the number of live tickets of the caller less the arguments, at all 22,750 metered call checks.
- **No "+1 in the second run" is needed today.** A shared operand is compiled as **two copies of code**, not one copy run twice: SOURCE M/shared.py:3-5, `expand` :67-98; the copies share only the visit counter and the literal (R/a1_runtime.c:931-936). Each copy is a node of its own with its own place. RUN: `S+S`, S = `T+T`, T = `f(x)`: four nodes, kept 1, 2, 2, 3. With "one node for both positions", which shared.py:9 names as another way, one constant would no longer do.
- The runtime *could* count the caller's tickets instead, with no word from the compiler, but it scans the whole table twice for each call. PROPOSED: the constant in the image, and in development images the count beside it as a guard.
- At the return the same constant is taken off again. `f->call` names the call (R/a1_runtime.c:1020). So no frame grows and no frame limit moves.
- **Jumps** are known at compile time: M/arms.py:258-268, printed as `a1_tail` (M/calls.py:530-548, :1247), and handed to `event_step` as `tail` (R/a1_runtime.c:1776-1778). Mutual last calls are no jumps there either. `prepare_stop` doesn't get `tail` yet.

## 4. Shares of a division

SOURCE R/a4_event.h:184-200, commit R/a1_runtime.c:1168-1170, :1199. Quotient and remainder are blocks of their own with their own widths, the pair is a third with 1 + 2 = 3. All three start in one commit; q and r then have one owner each, the pair's slot. So `get(divmod(..),0)` keeps q alive while r and the pair die, and the sum needs no special case. By zero: only the pair is formed, 3 cells; zero is a pool block, the dividend keeps its own share. Shorter dividend: q and r are new blocks (R/a4_event.h:208). RUN: a meter that adds only 3 for a division differs in 43 of 204 runs.

## 5. Who would notice a mistake?

No present check looks at an amount. A record has names and prices, not lifetimes.

| Mistake | Seen today by | Not seen today |
|---|---|---|
| compiler prints a release late, early or not at all | `verify_definition` M/calls.py:569-747; M/check_image.py:196-255 (jumps); D/plan_runs.py ("a release one step late", part texts; compares the full cells at every payment) | - |
| the runtime frees late, but before the end | D/a1_release.py by its counts (not run here). D/a1_jumps.py `counted` sees only growth with the number of turns (:158-161) | **all comparisons of streams**, see below |
| an owner lost or never released | the live record: a4_set.py:59, a4_ends.py:77, a1_form.py `balanced` | - |
| share of a case, tuple, division or number wrong; share added twice | - | everything |
| kept places wrong, jump charged, call not taken off at the return | - | everything; plan_runs.py has the needed numbers |
| check at the wrong place, or after the guard or the planned stop | - | everything. e3_stops.py has the pattern |
| refusal after a block was made and dropped | live record if the block leaks | if it is dropped, allocated = freed still holds |

RUN, planted: values with slots are freed only at the next release. 51 of 51 drawn programs gave the same stdout and the same live record. `a4_ends.py` (51 runs, 3 twins), `a4_set.py --set small --part 1/6` (29 documents, 116 runs) and `a4_compared.py --starts --part 1/4` (88 runs) all passed on it. The meter's checks differed in 29 of the 51 programs. **So L turns a harmless delay into a wrong stop, and today's streams can't warn.**
RUN, planted in the meter, 60 programs, 204 runs each: case counted 1: 83 runs differ; jump charged: 27; arguments charged: 126; one printed release a step late: 10. The jump fault is rare: a kept test needs loops chosen for it.

PROPOSED kept test: drawn programs, L = `largest_alive` and one less, every LiveCheck against the reference, and the sum after close = 0 (this alone saw every share fault).

## 6. The work, in order

| # | Step | Files | Lines, about | Waits for |
|--:|---|---|--:|---|
| 1 | Profile, third grant, missing grant, image flag | M/a2_subject.py, a2_export.py, a1_emit.py, calls.py, choices.py; runtime m1_runtime.h, integration/child.c:333, R/a1_runtime.c:2023, R/a1_records.c:587 | 40 | name and number of the edition |
| 2 | Kept constant for each call: node column, image check | M/calls.py `row`, `report_only`; M/arms.py; R/a1.h; `valid` | 30 | **Q1** |
| 3 | Two sums and the largest | R/a1.h, a1_runtime.c (`expire`, `commit`, `a1_return`) | 25 | Q1 |
| 4 | The check in `prepare_stop`, entry too, new state | R/a1_runtime.c, a1_order.h, a4_event.h | 30 | 3 |
| 5 | Record: fragment, axis, phase, holds, unreached line, `largest_alive` | R/a1_records.c, a1_rules.h | 60 | names of A-e |
| 6 | Result as a list | R/a1_records.c:944-1022 | 120 | **Q3** only; can go alone |
| 7 | plan_runs.py: price, kept, sums in `Plan` and `Meaning`; twins | D/plan_runs.py | 120 | 2-5 |
| 8 | Kept starts, streams of the reference, twins, drawn test; stops as in e3_stops | D/ two new files | 250 | frozen reference |
| 9 | Receiving side: a1_compare.py, p2_gate and receivers know the profile | integration/, a1_compare.py | 40 | 1 |

Steps 1 to 5 are about 185 lines of product. The meter shows that 3 and 4 are small; 5 to 8 are guesses.

- **Q1 = no** (F for each definition): step 2 prints F with each definition instead, a call adds F at its commit. About the same size. Kept places aren't needed.
- **Q2 = no** (a name ends at its last read) is the expensive answer. The compiler must release at last reads, so `lower_body`, `verify_definition`, `leaving`, check_image and plan_runs change: 300 lines or more. And the record stands in the way: a read of a rule's variable takes the argument's origin from the *parameter's* ticket, because "the parameter keeps the argument for as long as the variable lives" (R/a1_rules.h:104-115). An unreadable parameter could not go at the match before that text is moved to the variable. Same names, no such work with Q2 = yes.
- **Q3 = no**: step 6 falls away. A shared result can then still stop at 4,000,000 bytes, exit 3.

## The earlier RESULT.md

I checked its line references and its claims on freeing, lets, guard order, block size and frames against its base and this copy, by reading: right. Two limits: it covers a3b-pair, so a division's three blocks and the seven's limits aren't in it, and "a let's value stays until the let's body ends" leaves out the jump, which ends it earlier. Its measured numbers: NOT RUN again.

## Runs (gcc 13 on Linux with stand-ins for Windows calls; at most 2 at once)

- `python3 -B tools/proto.py 0 40` -> `bad 0`; `.. 1000 450` -> 1,648 runs, 19,041 checks, `bad 0`; `.. 5000 450` -> 1,664 runs, 18,326 checks, `bad 0`; `GW=4000 .. 20000 150` -> 560 runs, 23,572 checks, `bad 0 Counter()`. Totals above are the last three (out1-3.txt).
- `python3 -B tools/proto.py 1000 60 case|parts|tail|arguments|late` -> `bad 83`, `43`, `27`, `126`, `10`
- `python3 -B tools/more.py 60` -> `51 same stdout`, `51 same live record`, `29 meter differs`; `python3 -B tools/guard.py` -> `stack guard` / `live`, see 2
- `python3 -B D/plan_runs.py` -> `plan runs: pass` (51 s). `D/a1_frames.py`: exit 0
- `tools/on_linux.py D/a4_ends.py`, `D/a4_set.py --set small --part 1/6`, `D/a4_compared.py --starts --part 1/4`: failed [] or 0, unplanted and planted

NOT RUN: Windows and the pinned gcc; a1_release.py (its harness needs a Windows declaration; tried, does not compile here); a1_jumps, a1_rules, e3_stops, a1_sparse; linked-exact and development mode under the meter; the bytes of the live refusal's record against the reference (my record has no LiveCheck fragment); the list of A-e.5; long numbers under the meter.
