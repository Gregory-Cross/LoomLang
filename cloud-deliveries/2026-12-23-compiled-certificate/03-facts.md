# Is the list of seven runtime facts complete?

(Made by a subagent; the reviewer repeated a sample. Its scripts are in `facts/`.)

No. For the contributor's fragment (one plain unary definition, no call) it names the right helpers but leaves out the start of a run, its end, the
account and most of the C side. For programs with calls, lets, analyses, rules or shared operands it states nothing: 10 helpers are missing.
Line numbers: `compiler/m2/runtime/a1_runtime.c` unless a file is named. Clone at its present HEAD; S/repo has the same runtime, machine and child.c (diff).
SOURCE = read or measured here. INFERENCE = my conclusion. gcc 13.3 and clang on Linux with the rig's stand-ins for Windows. NOT RUN: anything on Windows.

## 1. The facts that are needed

"List" = number in 0438/ASSUMPTIONS.md. Tests: files in `compiler/m2/development` unless a path is given; they plant "twins" (edited runtime text) and compare
streams. I read them and did not run them (NOT RUN: they need the Windows toolchain). Proof methods are PROPOSED.

| # | Fact, given that the cells are as the text's plan says | List | Tested in, and what is observed | Proof |
|---|---|---|---|---|
| F1 | Offer: `child.c` turns the frame into exactly the document's pool, grants, selection, schedule; refuses the rest | 1 in part (says "bound", names no decoder) | e3_offer.py, a1_offer.py, runtime_finds.py: record, exit 2, words | grammar round trip, bounded model check |
| F2 | `valid` (1750), `same_declarations`, `valid_schedule`, grounds (1894-1990): a wrong image or a ground never reaches a1_root; a good one always does | **missing** | a1_analysis.py:117-137, e3_shared.py:41-58 ("Admission shape"), e3_offer.py (grounds) | read off as a predicate; prove `valid` implies the index bounds that helpers use |
| F3 | Pool: `check_catalogue`, `install`, `install_constants`, `natural_name` (379-690): `literals[i]` is the value of the row's label, zero is named canonical, none and the empty tuple exist once, widths right | **missing** (1 speaks of the start only) | a1_offer.py ("literals by number"), e3_offer.py | induction on the offer's entries |
| F4 | `a1_step` = visit + 1, before-quote stop, quote, work before construction, hold stop, Stage, record, commit (1510, 1076-1190, 1193-1500) | 3; it cites 1510-1717, but prices, commit and sample lie outside that range | a1_order, a1_case, a1_kinds, a1_form, e3_stops (every visit at all three boundaries): stream digests | refinement for each operation against the edition's row |
| F5 | Naturals: `a1_nat.c`, `m1_nat.c`: width, sum, floor difference, decimal, quote | 3, in the words "correct values/price" only | a1_differential.py (97-digit edges, 20,000 draws: value, width, W, bounds) | loop invariants; the best candidate for a machine proof |
| F6 | `a1_step` answers true exactly when paid and sent; after false nothing more is paid | 3 in part, 5 | e3_stops.py, a1_case.py (unsent, unstored lines) | case split on `e.state` at 1716 |
| F7 | `a1_tail` = `a1_step` without the depth test (1718) | **missing** | a1_jumps.py (`whole`, `wrong_frames`), check_image.py `checked_sites` | one line of text |
| F8 | Depth: a call at level 64 stops after its hold with "stack guard" | **missing** | a1_jumps.json, a1_rules.json (`whole`: a 65th frame), rows DC2, DC3 in machine/call_twins.py | invariant level = frames |
| F9 | `a1_open`, `a1_close`, `landing`: the open set belongs to this call, and the payment that supplies argument j writes place j | **missing** | call_twins.py A432, CA1-set, CA1p-set; a1_analysis.py:95 | stack discipline of `sets` |
| F10 | After a paid call `r->activation`, `r->prefix`, `visits[call]` are the new number, the call's ordinal and visit. The TEXT reads them (machine/calls.py:1123) | **missing** | only indirectly, by streams with calls | postcondition of `commit` |
| F11 | `a1_receive`: moves the ticket, sets holder, activation, payer (980) | **missing** | a1_rules.py:113, 115 | frame rule |
| F12 | `a1_return`: result gets the caller's activation and the CALL's site, visit, ordinal; origin cleared (992) | **missing** | call_twins.py CA1-ticket, CP4; a1_analysis.py:92 (origin). No twin found that edits site or visit | frame rule |
| F13 | `a1_jump`: all checks before the first move, new number and prefix, same level and origin (1035) | **missing** | a1_jumps.py:84-111 | permutation of cells |
| F14 | `a1_bind`: record of the let, then the move; `bound` = prefix (914, a1_case.h:44) | **missing** | a1_case.py:114-119 | frame rule |
| F15 | `a1_enter`, `a1_select`: visit, the arm's number or the number past the last arm, -1 is a stop; the answer fits an `int` (a1_analysis.h:112, 127) | **missing** | a1_analysis.py:87-131 | case split on the tag |
| F16 | `a1_match`: first rule that fits, own cells for the variables (a1_rules.h:139) | **missing** | a1_rules.py, a1_compared.py | induction on rules and depth |
| F17 | `a1_release`: empties that cell and frees that ticket, prints nothing; `cleanup` accepts an empty cell (783) | 4 | a1_release.py + .c (native graphs, counts), call_twins.py A431, CP1 | reference-count invariant |
| F18 | `a1_move`: root cell to projection, activation 0 (854) | 4 | call_twins.py CP1-move, streams | frame rule |
| F19 | `a1_abandon`: closes only sets of this activation, prints nothing (901) | 5 | streams of cut calls; no twin found | loop invariant |
| F20 | `a1_project`: one line, value or stop, the sample if linked-exact (a1_records.c:913) | 6 | a1_offer.py (limits), a1_kinds.py | induction on the value |
| F21 | Sample: taken at the commit with the selected definition, occurrence AND visit, after its debit (1184-1187) | 6 in one word | linked-exact digests of all stored starts. `sampled` and `sample_*` occur in no file of `development`: no twin of its own | one conditional |
| F22 | Printer (a1_records.c:563): every member is a function of row, offer, state; pending operands are found through parent, position and cells of all callers | 6 | the same streams | refinement; largest text |
| F23 | `first`: the copies of a shared operand have one visit counter and one literal (1524, 1543) | **missing** | e3_shared.py:41-58 | one line, from `valid_copies` |
| F24 | Tables: counts and capacity suffice for 64 frames; too small gives a fault, never a write outside | 2 in part ("N+1") | a1_analysis.py:125 (subjects), call_shapes.py, plan_runs.py for held cells | `plan` bound = maximum over chains |
| F25 | End: status of a1_root to exit code; `fault` wins over DONE; a memory-guard stop is exit 3 (1990-2018; child.c `finish`) | **missing** (5 and 7 say only "not success") | a1_sparse.py (receipts), streams' exits | finite table |
| F26 | Account: `live.c`, `walk`, `close_run`. A wrong count changes neither bytes nor exit, only the live record | **missing** | a1_release.py, a1_compare.py | invariant held = live tickets + slots of formed blocks |
| F27 | One run for each process: tickets, visits and projection are static and nobody clears them (child.c:615 calls once) | **missing** | none found | text: one call |

F7-F16 and F23 are outside the contributor's fragment, so this is no fault of the certificate, but the list cannot be reused for a wider one.
F2, F3, F21, F25, F26, F27 are needed inside the fragment too.

Most doubtful, with reasons:
1. **F8 with F24**: a fault shows at one depth only. The depth fault below was seen by neither bank.
2. **F12 and F10**: the text and three helpers share one protocol (number, prefix, visit, origin) that no list states. F12's visit fault was seen in 4 of 60.
3. **F21**: no twin; the contributor's documents cannot tell the sample from the last debit (all 505 select the last event).
4. **F4, order of stops**: work before construction is seen only if both are short at one tuple or case. Neither bank had that.
5. **F26**: whoever compares records only will never see it. No premise of the contributor names the live record.

Also SOURCE: the members `site` and `visit` of an open set's place are written (`commit`, 1117) and never read; check_call and a1_jump read `ordinal` only.

## 2. What the text relies on in C, written by nobody

Tested with scripts compile_a.py, compile_b.py, compile_c.py on 0438/EXAMPLES/leaf.c (equal to today's writer output after the prefix), sum and a deep start.
"Silent" = compiler and linker say nothing. If layouts of two units could differ, the program was not run.

| Property | Broken how | Noticed by |
|---|---|---|
| Prefix in program.c | without LOOM_A3 (also without A2) | compiler: `unknown type name m1_choice` |
| **Same prefix in every unit** | m1_runtime.c or child.c without LOOM_A3 | **nobody: compiles, links**. NOT RUN (other layout of node, image, offer) |
| | m1_records.c without A3; live.c without A1 | linker, undefined name |
| | m1_runtime.c or m1_records.c without A1 | compiler |
| | m1_nat.c, m1_admission.c (= a1_nat.c), live.c without A3; m1_nat.c, m1_admission.c, child.c, program.c without A1 | nobody; NOT RUN |
| | program.c with A1_OBSERVE or A1_FAIL_KIND (`run` has more members) | nobody; NOT RUN |
| Same layout options | program.c alone with -fpack-struct or -fshort-enums | nobody; NOT RUN |
| Same a1.h | program.c alone with the development header, A1_FILL 0 | compiler, by luck: `i<sizeof p` is always false |
| **A1_DEPTH** | 8 in m1_runtime.c, leaf | **nobody**, records equal |
| | 8 in m1_runtime.c, 62 frames | only the record (stops at the limit of frames) |
| | 65 in program.c; A1_FILL missing there | nobody, and harmless in a production text: neither name is used |
| Member order of `node`, `image` | a1.h: occ/site or parent/position exchanged | `valid`, "Admission shape" |
| | a1.h: image's definition/binder exchanged | only the record |
| Enum and printer agree | ADD/SUB or GET/LENGTH exchanged in a1.h (`op` in a1_records.c:123 has its own table) | only the record, and only of a start with these operations |
| Number of values in a row | one too many, one too few | compiler, but only by -Werror (with -Wextra for too few). Without it: links, record equal, since the value was 0 |
| Names not captured by macros | -DLOCAL=2 | compiler, at the enum |
| | `#define LOCAL LITERAL` after a1.h | `valid` |
| | `#define false true` after a1.h | nobody, record equal: `cleanup` matters only for an empty cell |
| One definition of each helper | text also defines a1_at_least or nat_compare | linker, multiple definition |
| | text has a static named `owner` | nobody, harmless |
| | **text defines `strcmp`** | **nobody**: it replaces the C library's in the whole image. The closed template excludes it |
| Declared helpers only | a1_abandom | compiler (-Werror) |
| Trigraphs | writer: `?` is written \077 (calls.py:862), name `n??/x` | nothing to notice, record equal |
| | `??=` by hand, -std=c11 -Wall -Werror | compiler |
| | `??=` by hand, -std=c11, no warnings | only the record (`#` is printed) |
| | `??=` by hand, -std=gnu11, no warnings asked | record equal: another -std gives another program |
| | `??/x` by hand, -std=c11 | compiler in any case, bad escape |
| Fields of the image | subject digest; profile | the runtime, "image or offer" |
| | edition 2 | `valid` |
| | binder's name; a site's name; a choice's count | only the record |
| Projection called | left out of the normal end | only the record: exit 0, live record "done", evidence ok |
| Status | normal end returns M1_OK | exit 2, "unexpected program status" |

Read, not tested (SOURCE for the place, INFERENCE for the effect):
- Zero initialization: `={0}` and static storage make generation 0, visits 0, empty cells. Guaranteed by C; needs F27.
- `sizeof(size_t)==8` is asserted in a1_runtime.c:11 only (compiled as m1_runtime.c), and it alone includes the 92-byte assertion of a1_case.h:39.
- `ticket.holder` is the address of a cell in a C frame. It must stay valid until the sweep, so no helper may run after a body returns with a full cell.
  Between `pass[]` and `a1_receive` the holder names the caller's cell that has been cleared already; no helper may read it there.
- `cell_name` (38) and `completed` (a1_records.c:147) add `sizeof "full destination"` to a string of the TEXT (`a1_cell_full`), the latter in every sound
  record with an operand. So these strings need that start; the text gives the runtime a fact here, not the other way round.
- Evaluation order: the text's calls have constant arguments without effects. `int b`: arms and rules must number below 2^31.
- Compound literals and `goto stop` over declarations are plain C11. `noinline` matters only to the image check, which reads functions by name.
- Binary mode of stdout: the runtime sets it (1900) and writes with WriteFile, but the rig's `_setmode` does nothing, so Linux cannot test it.
- C stack: largest generated frame 624 bytes in both banks (gcc -O0, Linux), 64 frames = 39,936 bytes. The real bound is static: check_image.py
  `planned_reserve`, with an assumed margin of 1 MiB (`STACK_MARGIN`, "provisional").

Who holds these in the project's own build: production_profile.py:57 makes the bundle again from the source and compares each unit's digest, so prefix, A1_DEPTH and
a1.h are bound there; m1/machine/production_build.py:207 demands exactly `-std=c11 -O0 -fno-inline -fno-lto -Wall -Wextra -Werror`. The C-text checker
sees the text without its prefix, so it must name both as premises.
Other compilers, unplanted, 40 + 60 documents, both modes and observers: gcc -O0, gcc -O2 -funsigned-char, clang -O1: no difference.

## 3. What the documents exercise

SOURCE (docs.py, reference streams). All 505: result, never a stop; grant always 1,000,000/1,000,000; no schedule; one activation; every visit 1; the selection is the last
event in all 505; get index always 0 and in range (256 documents); no pool number above 9. Unplanted all 505 compiled runs agree (production, both observers).
The 60 drawn programs of a3b-pair have a committed call each; 24 have a second visit, 23 stop, 25 search rules, 28 have a pool number of 33 digits or more; 1 has a get in range.

22 runs of faults.py: production images, both observers. Unplanted: 0 of 40, 0 of 60. A document counts once.

| Planted fault | 40 of the 505 | 60 drawn, with calls |
|---|---:|---:|
| price of add and sub one too high | 24 | 13 |
| position of a completed operand printed one off | 31 | 60 |
| sample taken at the next commit | 40 | 26 |
| get of the last index is out of range | 6 | **0** |
| a formed value's number does not advance | 13 | 6 |
| zero of the pool keeps its label | 21 | 14 |
| return keeps the visit of the inner payment | 0 | 4 |
| return keeps the inner activation (fault "holder pair") | 0 | 45 |
| ordinal of an argument's producer one off (fault) | 0 | 60 |
| a second visit is numbered 1 | 0 | 24 |
| projection shows the last debit, not the sampled | 0 | 51 |
| projection shows the final balances, not the sampled | 0 | 24 |
| stop before the quote comes at the hold | 0 | 2 |
| a grant that is just enough is refused | 0 | 8 |
| width of a two-word natural one short | 0 | 6 |
| `bound` of a let one early | 0 | 5 |
| payer of a parameter is the callee | 0 | 25 |
| depth test at level 63 | **0** | **0** |
| construction checked before work (tuple, case) | **0** | **0** |
| get always gives slot 0 | **0** | **0** |
| no carry from one word to the next | **0** | **0** |

The 505 kind sees 6 of 21, the drawn kind 16, together 17. The last four are real faults: a start by hand shows each (witness.py; the same starts are clean unplanted):
f(x)=f(x)+1 at W=127 (a 64th frame); a one-slot tuple at W=2, C=0; get index 1 of two; 2^32-1 plus 1.
INFERENCE: the blind spots of the 505 come from their shape, not from the number 40: no draw of that generator can stop, call, visit twice, or select an earlier event.

Cheapest repair, PROPOSED: add to the bank for each program the grants around each event, the three stops at one event, a selection that is not the
last event, pool numbers around 2^32, get at the first, last and next index, and one recursive start with W around the 64th frame.

## Files
env.sh, docs.py (banks, shapes), faults.py and faults.jsonl, witness.py, compile.py, compile_a.py, compile_b.py, compile_c.py, compilers.py, all505.py.
