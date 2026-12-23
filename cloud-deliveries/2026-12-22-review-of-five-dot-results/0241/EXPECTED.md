# 0241: expected answers, written before PROOF.md, REPORT.md and CONDITIONS.md were opened

Read before writing: check_image.py, reader/production_assembly.py, calls.py, arms.py, a1_bundle.py, production_profile.py
(compiler/m2/machine), production.py, production_build.py, machine.py (compiler/m1/machine), parts of a1_runtime.c and
a1_analysis.h, development/a1_jumps.py. Known of the report: only the headline claim in the task.

## What must hold
1. Two separate links. (a) assembly = image: every line of each of the seven .s files is decoded in the image and compared by
   operation, registers, constants, addresses, condition; data directives by bytes; unwind by bytes. (b) plan = assembly: only
   `planned_labels`, `planned_frames`, `planned_bound`, `checked_sites`. So all weakness against a wrong COMPILER is in (b).
2. (b) compares for each generated function: frame size; list of called generated functions in address order; set of
   (site, callee) of ordinary calls; set of sites paid by a1_tail and moved by a1_jump; if it has jumps, the entry
   sequence, the head and what follows the transfer; no other cycle but two kinds. Sets, not orders.
3. So it should NOT see: a missing, doubled or misnumbered a1_step / a1_open / a1_bind / a1_return / a1_move / a1_release /
   a1_enter / a1_select (the site is only looked at for tail, jump and generated calls); order of steps; which arm goes with
   which value of b; the argument registers other than r8; the tests of ordinary helpers' answers; the entry sequence of a
   function without a jump; the wiring of cells; the constant tables (they are tied to the .s, not to the plan);
   the bodies of the runtime.
4. The plan side is computed by the emitter's own modules (calls.lowered, arms.tail_calls). A fault there moves both sides.
5. The stack bound is an inequality over measured frames, at most DEPTH frames, plus an assumed margin. B_1 = own frame,
   B_(d+1)(f) = frame(f) + max over callees of B_d. It needs: the runtime refuses the frame DEPTH+1; no indirect or tail
   call between generated functions; helpers fit in the margin.
6. A self tail call is no edge. Replacing a planned ordinary self call by a jump, or the reverse, must be refused by site.

## Smallest cases that could break the claim
- one function, `a1_step(1); a1_step(2)` against `a1_step(2); a1_step(1)`; the first left out; the number 1 made 7.
- two arms with their conditions exchanged, or both arms' numbers of cells exchanged.
- a helper's answer tested with je instead of jne (non-jump site).
- two ordinary calls to one callee whose whole blocks change places: site set and callee list both stay.
- a planned call made unreachable: must be refused (the walk is over reachable code). A planned call reachable only on a
  wrong branch: not refused.
- a call moved to a path where it runs after a jump back: same set.

## Expected verdict on the headline
True in kind. The risk is over-claim in detail: "every ordered trace" is far from what is checked; and any theorem about
"dominance" of payment or "the frame's bound" needs premises on helpers and on the depth guard.
