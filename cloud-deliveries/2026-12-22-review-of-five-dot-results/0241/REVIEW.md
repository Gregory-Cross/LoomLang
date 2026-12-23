# Review of 0241: what the image check guarantees

**Verdict: PASS WITH NITS.** The narrow theorem is true under its named premises, except one sentence about ways back
into a function's head (fault 1), and that sentence repeats a gap of the check itself. The arithmetic is right. The
report is honest about what is not proved, but it says "no concrete counterexample identified"; there are many simple
ones, listed here. It names no kind of wrong image, so the owner's question is answered by this review, not by the report.

Words: CI = compiler/m2/machine/check_image.py. "Text" = the compiler's assembly output, program.s.
How tested: the project's printer made program.c; the local Linux gcc compiled it (-O0, Windows calling convention),
text only; CI's own functions compared it with the plan, on a record that I made from the text. No image was linked or run.
NOT RUN: the real reader on a real image, the Microsoft decoder, the mingw compiler, the launcher.

## 1. What the check compares (SOURCE)
There are two links, of very different strength.

**Image against text: strong.** compiler/m1/machine/production.py:98-334 and reader/production_assembly.py:72-262 compare each instruction of
all seven units: operation, condition, registers, constants, addresses. Data directives, unwind data and object bytes are
compared too. Text, objects and image are bound by SHA-256 in the build report, which the plan binds. Compiler path, digest,
arguments and `-O0` are checked from the build's records (production_build.py:10-12, 189-429). A changed instruction in the
image alone is refused. I tested the reader's operand comparison on 8 pairs (check_stack.py).

**Text against plan: narrow.** Only these things, for `root` and each `definition_N`:
| Compared | Where |
|---|---|
| names of labels and functions | CI:24-33, 281-287 |
| frame size of each function; below 4,000 bytes | CI:44-70 |
| the callees of ordinary calls, in address order; the bound B | CI:76-93 |
| the set of (site, callee) of reachable ordinary calls | CI:222 |
| the sets of sites that pay with a1_tail and move with a1_jump; the same site for both | CI:198-215, 223-224 |
| if the function has a jump: helpers of the entry, first helper after the head, landing after the transfer | CI:152-160, 175-179, 206 |
| no other cycle, but for two loops (with a gap, fault 1) | CI:225-264 |
| B + fill + 1 MiB margin <= stack reserve | CI:299-307 |

**Ignored in text against plan:** the order of helpers; a missing or doubled helper; the site or cell number of step, open,
bind, enter, select, return, move, release; every register but r8; helpers' answers except a1_jump's and the entry's; which arm
belongs to which number; the entry of a function without a jump; returned values; clearing and copying of cells; the constant
tables; movement of the stack pointer after the entry; a1_root, the diagnostics and all bodies of the runtime.

## 2. Kinds of wrong image that pass (main question)
Changed toys: 26 pass the image check. Eight planted controls are refused, so the harness works (OUTPUT-kinds.txt).
The order is by likelihood, then by cost of the further check. The likelihoods are INFERENCE: nobody has counted such faults.

| Rank | Kind | Confirmed by a toy | What would refuse it | Cost |
|---|---|---|---|---|
| 1 | H. A wrong rule in the modules shared by printer and plan (arms.tail_calls, calls.lowered): both sides agree | yes: no self call jumps, passes | frozen answers or the reference run on a program that needs the rule; a second author's planner | middle |
| 2 | C. Wrong branch: arms exchanged, an answer read the wrong way or not read, false returned for true | 6 | path check | small |
| 3 | A. Order, omission, wrong number of a step, release, bind; two calls exchanged; entry left out | 8 | path check | small |
| 4 | F. Data moves: another cell passed, a cell not cleared, the frame not cleared | 3 | path check extended to cells | middle |
| 5 | G. A wrong row in a constant table | 1 | print the rows a second time from the plan, compare with the directives | small |
| 6 | E. Wrong frame address, wrong cleanup flag, cleanup starts too low | 3 | path check | small |
| 7 | B. An ordinary call without its payment | 1 | path check | small |
| 8 | D. A way back into the head or the entry without a transfer | 2 | repair of fault 1, or path check | very small |
| 9 | I. The stack pointer moves inside the body, so each jump takes more stack | 1 | refuse such a move after the entry | very small |
| 10 | J. Code outside the generated functions, such as a1_root or a helper's body | 1 (a1_root) | pin the digest of the text of the six fixed units; tests of the runtime | small |

Limits of this answer:
- "Passes" means CI's plan comparison. For a compiler fault the image equals the text, so the reader has nothing to refuse.
  For I and G this is by reading: the reader compares unwind data with the entry only, and data with the directives only.
- Other layers stand behind the check. The printer's own check (calls.py:921-988) covers printed C, not the text. The
  runtime's guards and the comparison of streams would refuse many of these on a run that reaches the fault. A fault on a
  path that no tested run takes is what stays open.
- For J: in production the six other units do not depend on the program, only on the profile (a1_bundle.py:12-31;
  INFERENCE). One pinned digest for each profile would let a test of the runtime count for every program.

**The path check (PROPOSED prototype, path_check.py, about 200 lines).** It walks the text and the lowered code together and
asks at every call: is this helper, with this number, possible here in the plan? It follows each answer separately. It
takes the right text of all 66 different programs of a1_jumps.json and refuses 21 of the 26 changed toys (not F, G, J).
It answers the report's OPEN 1 for helper order at -O0. It is no proof: it shares the planner (kind H), knows only the
forms seen here, does not check tests of r->fault, and must be tried on real mingw text and reviewed first.

## 3. Faults
1. **CI:238-240 with 197, and PROOF.md section 2 item 4 ("checks a restricted graph for additional cycles").** All edges into
   the head are taken out of the cycle graph, and permission to enter is given after *any* a1_step in root, or after a second
   pass of a1_close, while the walk has met no payment and no call. So these pass: root goes back to its head after an
   ordinary step; a function starts its entry again after a step. The permission also depends on the order in which the
   walk takes branches. This is a gap in the check, not a known wrong image. The report saw the odd bookkeeping (PROOF
   section 1) and did not follow it.
   Smallest repair (PROPOSED, tried): in the cycle graph drop only the successful way out of `call a1_jump`, not every edge to
   the head. Then both are refused, all 8 controls stay refused, all 66 right texts pass. Repair of the report: "additional
   cycles, except those through the head".
2. **OPEN.md, item 1: "We did not identify a concrete counterexample".** True as a record, but misleading for the owner. Section 2
   gives them. Repair: point to this table.
3. **CONDITIONS.md, row CI 127-143.** It should say that answers are read only for a1_jump and the entry of a jumping function.
   All others are unread; that is kind C.
4. **PROOF.md, FRAME-BOUND.** Its premise "at most D frames" is named but its cause is not: see section 5.
5. **PROOF.md section 2 item 2.** The rule for r8 is sound only because the reader admits few operations. `xchg` would break
   CI:163-170, and the reader refuses it. I checked all 171 admitted operations. The premise should be named.

## 4. Is the narrow theorem true? (question c)
Yes, for call pairs, jump sites, landing, frames and inequality. Steps followed: the walk takes both ways at each condition, so
every feasible prefix is covered; the state is finite; the sets are compared for equality. Premises to add: the reader's
list of operations (fault 5); a helper returns to the next instruction with the frame intact; no indirect branch (the
reader refuses it); the stack pointer stays still (kind I), for "same physical frame". Item 4 needs fault 1's repair.

## 5. Arithmetic and stack (question d)
| Number | Report | Mine |
|---|---|---|
| chain 160+176+512 | 848 | 848 |
| alternatives 160+max(176,512) | 672 | 672 |
| development sum with fill 544 and margin 1,048,576 | 1,049,968 | same |
| production sum; difference | 1,049,424; 544 | same |
| depth limit | 64 | 64 (a1_emit.py:24) |
| public inputs; output files; hand controls | 10; 12; 7 | same; all SHA-256 match |
| times in START.txt, HANDOFF.md, CHECK.log | - | NOT CHECKED, nothing to compare with |

Recurrence: a1_bundle.stack_walk equals my trial of every chain on 1,152 cases (three functions, depths 1 to 6); a planted
version one frame short differs on 575. So it is B_1 = s, B_(d+1) = s + max over callees of B_d. **The self-replacement claim holds:**
a jump gives no edge (336 against 11,248 for a call that repeats to depth 64).
Premises: runtime depth guard, a1_runtime.c:1457, acts in the *payment* of an ordinary call. An unpaid call (kind B)
passes the image check and never meets the guard. The level itself is set by generated code that nobody compares. So the
inequality in CI is right, but "no run uses more stack" needs kinds B and I excluded. The margin is an assumption, as
a1_bundle.py:36-38 says.

## 6. Does the report say more than the check does? (question e)
Only in fault 1. Elsewhere it says less or hedges. The headline is right, and weaker than the facts allow: not only is path
correctness unproved, it is false for a wrong text of kinds A to E.

## 7. Source references
I looked up the line ranges of CI, calls.py, arms.py, a1_emit.py, a1_frames.py, a1.h, a1_analysis.h, a1_case.h, record_units.py
and EDITION.md cited in the five documents.
| Pages | Result |
|---|---|
| CI, calls.py, arms.py, a1_emit.py | OK |
| a1_frames.py 7-17, 118-126, 463-479, 534-535 | OK; 118-126 test the arithmetic, not the runtime's depth |
| a1.h, a1_analysis.h, a1_case.h, record_units.py | OK |
| EDITION.md 3-126 | OK |
| WRONG or OFF BY LINES | none found |

## 8. What can be used now
- The owner and the compiler's authors: section 1 as the statement of the gate, section 2 as the list of work.
- Order of work (PROPOSED): repair fault 1; add the stack-pointer rule; review the path check and try it on real text; the
  table comparison; the pinned digests; then cells. An independent planner is the only answer to kind H.
- The report's conditional theorem can be cited with fault 1's exception.
- Lesson: ask of each gate not only what it proves but which single change it would let through, and try it on the
  gate's own functions. Here that took seconds and found a gap that reading had passed over.
- New idea: keep changed toys like these as a standing test of the gate, beside a1_jumps.py's WRONG list, which has only
  changes that must be refused.

Files: EXPECTED.md, toy.py, check_kinds.py, path_check.py, check_stack.py, OUTPUT-kinds.txt, OUTPUT-stack.txt.
