# Review of 0223: what the printed C means

**Verdict: PASS WITH NITS**, for the result as it calls itself: a PARTIAL desk study with a reader for a fragment, at commit 1ed6404.
Its rules hold there and its 20 hand texts are byte for byte what the real printer prints. It is **not** a description of the C
printed at the base commit 724fd4f: every E3 unit has forms without a rule.

## Use
- Use now: the meaning table as a list of rules for E2 programs without choices (its rows were tested below by running real units);
  the 20 trees and texts as test data; the reader's idea (text to plan, then compare with a plan from the source).
- Don't use: as a reader of whole units, as a check of a release, a frame or a step order without the second plan, or for E3.

## What to correct first
1. **E3 is out of date** (REPORT section 1, section 3, table; FREEZE rows "Analysis" and "E3 starts"). SOURCE: at the pin `check_profile`
   refused E3 (C342-350). At the base it prints E3. Repair: add the rules of section 3 below, and 19 columns for a node row.
2. **`a1_bind` is out of date for E3.** The table says a let is only a move. At the base `extend` (a1_case.h) first sends a record line and
   can fail there. The value then stays in its temporary. Repair: "in E3 a line is sent before the move; if it fails nothing has moved".
3. **One wrong citation.** C638-736 is `form` and `storage` (checks and array bounds). It does not allocate places. That is C206-310.
   47 of 48 citations that I tested hold; with all ranges moved by 60 lines, 0 hold.
4. **The form `CASE` in an E2 row is missing** in the reader's operations and is not named as a limit. 10 of the 204 distinct E2 units have it.
5. **The reader checks no relation between a body and the table.** The report says this only in general words. See question 5.
6. **Line ends.** `str.splitlines` also cuts at U+001C and others. A text with U+001C for a line end gives the same plan, and gcc says
   "stray '\34' in program". Repair: split at "\n" only. Premise: the printer writes only "\n"; true in all units printed here.

## 1. Real printed C (EXECUTED; print_units.py, compile_all.sh, run_units.py, own_starts.py)
- The compiler's own `a1_bundle.bundle` was imported from a scratch copy. 1,321 starts of the repository: 1,197 bundles (1,195 with a
  body, 2 that only report), 124 refusals. Of 29 own starts 25 print a body, 2 only report, 2 are refused. All printed units are ASCII.
- E3 mixed, 20 starts: 15 print a body. **CallShort, Fail, MixB are refused: "rules not supported yet"**. NoAnalysis and NoRules print an
  image that only reports. Direct and ThroughLet print, and their run then refuses: "analysis as a live primitive operand at d.n2" (d.n4).
- Own refusals: a rule: "rules not supported yet"; a case number 2^64: "a case number beyond a machine word not supported yet".
  A missing branch or an undeclared choice prints a report-only image. A subject of a wrong kind prints and runs (none).
- A scheduled stop is not in the text: two starts that differ in the cause and the names differ only in the digest in `program`.
- gcc 13.3 and clang 18.1, `-std=c11 -Wall -Wextra -pedantic -fsyntax-only`: **no message on all 443 distinct units** of the repository,
  each with its bundle's headers. Own hard starts: 2 texts over 4,095 characters are reported, and clang refuses 300 nested analyses.
  Plant: without `body:` both compilers refuse.
- Whole programs were built on Linux (gcc -O1, address and undefined-behaviour sanitizers) with two small shims, `windows.h` and `io.h`:
  handles are file descriptors, binary mode does nothing. 1,197 bundles, both observers, 2,394 runs, compared with the reference evaluator byte for byte:

| outcome | runs | |
|---|---:|---|
| same bytes, owners level, no sanitizer message | 2,226 | |
| both refuse, both write nothing | 138 | malformed offers, 2 pre-entry faults, analysis as a live operand |
| other stream | 14 | all are the known depth limit of 64: the first other line is the native "stack guard" stop (looked up for 4 starts) |
| the reference refuses the start | 4 | MR-schedule, "no priced event at d0.n0" |
| no offer can be made | 12 | "pool value outside A-1" |

- Own starts: 52 of 54 runs same, 2 both refuse. Development mode, 86 bundles: 166 same, 6 both refuse. **No sanitizer message in any run.**
- Plants: last release removed: the stream stays the same but the owners' line shows 1 owner left. Last step removed: seen.
  Frame one cell shorter: "stack-buffer-overflow". So a stream comparison alone does not see a missing release.

## 2. The rules of the table and of FREEZE (C clauses from N1570, **known, not fetched**)
| rule | judgment |
|---|---|
| frame and activation, `{0}`, designated members | RIGHT (6.7.9p10, p19, p21). Add: the frame's size is in no table, so no runtime test can see a wrong one |
| node row, 16 columns | RIGHT at the pin; OUT OF DATE for E3: 19 columns (choice, alternative, arms); one site can have two rows (`first`) |
| strings as JSON text | RIGHT at the pin (C739); OUT OF DATE: now `c_string` writes all but `A-Za-z0-9_. -` as three-digit octal |
| open, step (entry, literal, local, add, sub, tuple, get, length) | RIGHT for E2. INCOMPLETE for E3: `case` and `compare` are steps too |
| `a1_bind` | RIGHT for E2, OUT OF DATE for E3 (above) |
| CALL then pass; receive, close; return | RIGHT. INCOMPLETE: no rule that the `pass` array lives only in its inner block (6.2.4p6); see section 4 |
| tail, jump, `goto body` | RIGHT; OUT OF DATE in one point: the jump can now stand inside branches, and other paths can end normally |
| release, sweep, abandon | RIGHT. The unsigned descending loop: RIGHT (6.2.5p9), n-1 to 0, the wrapped value is never used |
| move, project; stop edges, false results | RIGHT. "False does not mean no paid step" is a good and needed rule |
| E1 root with `a1_move(..) \|\| !a1_release(..)` | RIGHT (6.5.14p4) as inventory; the reader does not read it (28 of 57 distinct E1 units) |
| "pass-list order is immaterial" | RIGHT. 6.7.9p23 leaves the order open; every printed initializer only reads |
| analysis lines | listed as future and unreachable: OUT OF DATE, and no meaning is given |

## 3. Census (constructs.py, own tokenizer and parser; every other form stops it; plant `do ... while` stops it)
490 distinct units parsed, 0 failed. The full list with counts is in constructs.log. **Forms without a meaning rule in the result:**
- needed for choices and analyses: `int b;` without initializer (21 units), `b=a1_select(..); if(b<0) goto stop;`, `if(b==0) {`,
  `} else if(b==k) {`, `a1_enter`, the tables `arms_i`, `declared`, `choices`, `spoiled`, `open_subject loom_a1_subjects[N]`,
  the last 11 columns of `image`, the suffix `u` (numbers from 2^63), the report-only image with an empty `root`;
- needed for shared operands: `first[]`;
- needed for stops: nothing in the text (the offer carries the stop). The rule must say which helper sends what before it returns false;
- in every unit, named in FREEZE without a meaning: `?:`, `switch` (also with an empty body), `case`, `break`, `sizeof p`, `volatile`,
  `(void)`, prototypes without parameter names, `#define`, `#include`, `A1_GUARD`, `noinline`, `unused`, `(cell){0}`.
- Never printed: `while`, `do`, `&&`, arithmetic on values, casts except `(void)`, zero-length arrays, empty braces, function pointers.

PROPOSED rules for the main gap. `b=a1_select(r,&f,i)`: -1 stops; else k is the path, its variable is bound, the subject is released.
In an `else if` chain exactly the block of path k runs. With k past the last path no block runs: none is already in the join's cell.
`b` is always written before it is read. It may not be read again after a block, since an inner analysis writes it. The chain guarantees this.

## 4. Undefined, unspecified and implementation-defined behaviour
| topic | place, clause | can it happen? | smallest repair |
|---|---|---|---|
| order in initializers and arguments | `origin={..}`, `pass[]={..}`; 6.7.9p23, 6.5.2.2p10 | no: only reads | none; keep the rule "no call in an initializer" |
| `b` without a value | `int b;`; 6.7.9p10 | no: `select` stands before each chain | none |
| jumps | `goto stop`, `goto body`; 6.8.6.1p1, 6.2.4p6 | no: no variable-length array; both labels stand after all declarations, so no `{0}` runs again | none. A label before `cell frame` would clear live cells |
| `{0}` literal | `(cell){0}`; 6.5.2.5p5 | no: copied at once | none |
| pointers into dead frames | the ticket's `holder`; 6.2.4p2 | after a fault, tickets can keep one. INFERENCE from reading: close looks only at `box` | none; or clear `holder` at close |
| sweep wrap | `i-->0`; 6.2.5p9 | defined | none |
| zero-length arrays, empty braces | 6.7.6.2p1 | no: sentinels in `written`, `declared`, `choices`, `spoiled`; other arrays printed only if non-empty | none |
| octal escapes, trigraphs | `\303\274`; 6.4.4.4, 5.2.1.1 | no: always three digits, and `?` is escaped (own start `names`) | none |
| big constants | `9223372036854775813u`; 6.4.4.1 | no: `u` from 2^63, refused from 2^64 | none |
| string length 4,095 | 5.2.4.1p1 | **yes**: a name of 5,000 letters is accepted. gcc takes it | note the limit, or refuse long names |
| 127 nested blocks | `else if` is nesting (6.8.4p3); 5.2.4.1p1 | **yes** for 128 or more arms or nested analyses; gcc took 600 arms and 300 levels, clang stops at 256 brackets | note "gcc only"; the frame limit of 4,000 bytes (24 per cell) refuses about 166 cells before |
| 1,023 `case` labels | `switch(call)`; 5.2.4.1p1 | only with over 1,023 call sites; most seen: 64 | note |
| external and reserved names | 5.2.4.1, 7.1.3 | no: at most 18 characters, no leading `_`. `ENTRY` would meet POSIX search.h, which nothing includes | none |
| attributes, `noinline`, frame sizes | extension, 4p6 | needed for the frame measurement | bind the compiler, as the build does |
| stack overflow | outside the standard | guarded: at most 64 frames, each under 4,000 bytes; Windows run NOT RUN | none |
| strict aliasing, longjmp, SEH | | none in the printed text | none |

## 5. The evidence
- 87 rows and 410 markers: recounted from the texts by an own rule: **87 and 410**.
- compare_fixtures.py makes an E2 start from each of the 20 trees and prints it. **All 20 hand texts equal the real lines byte for byte**, at
  the pin and at the base; one changed release makes all 20 differ. This is stronger than what the author could claim. Those 20 real units also ran: 40 of 40 same.
- The author's agreement alone shows that two notations by one author match. The 20 refusals show one thing 20 times: a `;` is needed
  at the end of the first line. The 20 comparisons show that 20 different programs have different plans. No near-wrong text was tried, and the report says so.
- grammar_check.py (my transcription of the line forms; the reader was not run): **no whole real unit is accepted, all stop at line 1 (`#define`)**.
  Of the cut-out fragment at the pin: 193 of 204 distinct E2 units have only accepted lines, 10 have `CASE`, 1 passes a cap;
  E1 26 of 57. At the base: E3 0 of 182. All 1,015 units printed at the pin are the same bytes at the base.
- Smallest wrong texts that the reader alone takes (from reading it; my transcription takes their lines, and I ran the first four as programs):
  `a1_step(r,&f,7)` in a table of 2 nodes; two steps in the other order (04-sub); one release left out; frame and sweep of 1 cell where 2 are needed
  (address sanitizer: stack overflow); two labels `body:`. All but U+001C (above) would be seen by the comparison with a right source plan. So the plan carries the proof.

## 6. Before the next use
Add to the reader: the prefix and wrapper lines, E3 columns and tables, analysis blocks; and inside the reader: each step's node exists and belongs to this
function, each cell is below the frame's size, one `body:`, one step per node. Then test it on the 443 real units, not on hand texts.

## NOT RUN
The author's scripts; the Windows build with the pinned compiler; frame measurement; planted development variants (`--plant` of the compiler);
rules (refused by the compiler); fetching the C standard; a proof that a `holder` of a dead frame is never read.

Corrections to EXPECTED.md: I expected only an agreement of two hand models; the texts turned out to be the real ones.

Lesson: a printed unit with 40 lines of shim runs on Linux under sanitizers, so "NOT RUN" was avoidable.
New idea: run all bound starts this way after each compiler patch; it takes about five minutes and also reads the owners' line.
