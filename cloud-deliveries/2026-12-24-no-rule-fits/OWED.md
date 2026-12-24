# What a compiled program owes when no rule fits

Written 2026-12-24T10:01:02Z, before UNMATCHED.patch, its DESIGN.md or its REPORT.md was opened (I had seen only their names, the line counts and the commit titles). SOURCE = the pages of editions 3 and 4 and the `contract` in E3's descriptor (B04 = line 76/78, B05 = 80/82, B06 = 86/88, B07 = 90, B13 = 70/72, A12 = 92/94), unless marked.

## The answer

| | Owed | Where |
|---|---|---|
| **Price** | The call pays [1,0], once. The search, each rejected head and the ending cost nothing. The rest of the grant stays as it is after the call; with 0 left the search still runs | E3-b `call.ordinary`, *Free steps*; B06 |
| **Order** | arguments left to right; line of the paid call; heads from rule 0, parameters from 1, depth from 0, for each new activation, also after a jump; **one** `rule-selection` line; `public-projection`. Nothing between and nothing after | MEMBERS, *The lines of a run*; B05 |
| **The line** | `selection` "unmatched", `phase` "RuleSelection", `definition`, `occurrence`, `activation` of the caller, `target`, `visit`, `ready_arguments`, `call_commit_ordinal`, `callee_activation`, `rejected` with **every** rule in order (accesses, discarded bindings, position, reason), `failure` = {definition: the callee, argument_references: all in order, held: []}. No `selected` | E3-e, E3-h, MEMBERS |
| **What does not come** | no `analysis-subject-cut` for open analyses, no enclosing quote, no later operand, no debit, no Release, no new name. An operand of any of the twelve operations passes the failure on | MEMBERS line 13; B07; E4-b |
| **Projection** | `failure` = {held: [], payload: {arguments: each as a result is shown, definition}}; the accesses of all arguments in order, each marked `failure_argument` from 1, repeated for equal arguments. linked-exact adds `selected_debit` and `available`: just after the selected Commit, or [0,0] and what is left at the end | E3-e, MEMBERS |
| **Exit** | 0. It is a whole answer, not an incomplete run | E3-e *Endings*, E4-e |
| **Nearest failure** | the definition whose rules were tried, also after jumps and hand-overs: the latest incoming call, not the call that opened the frame | B06, B09, E3-c |

## Who holds what

1. Until the call's Commit: the caller's temporaries hold the arguments. A refused call leaves them there, sends `unreached`, tries no head. A stop at `before-quote`, `hold` or `commit` of the call sends no `rule-selection` line.
2. After the transfer: the parameter cells of the new activation hold them, one ticket each. The search **borrows**; tentative bindings own nothing.
3. No rule fits: check the whole vector (cells full, tickets, generations, blocks, witnesses, distinct; destinations empty) **before** the line. A failed check is an internal fault with no line. Then build the line, send it, and only then move positions 1 to k into terminal cells that lie outside every frame.
4. Unwind: innermost frame first; temporaries, binders, parameters, each in reverse; completed operands of open frames included; **not** the arguments, which are no longer there.
5. The projection reads the terminal cells. Then drop k to 1, then the check that no owner is left.

## If something else goes wrong just then

| Case | Owed |
|---|---|
| No storage for the `rule-selection` line | `record storage`: nothing of this line and nothing after it, no `memory guard` line (that is for the line of an *event*, and this isn't one). The arguments still lie in the parameters; unwind from there. Exit neither 0 nor 2. Record is a prefix |
| The line can't be sent, whole or in part | the same, and the part sent stays |
| No storage for the projection, or it can't be sent | the `rule-selection` line stands; drop the terminal cells; incomplete. Also when the text of an argument is too long (E3-e, *Size of the answer*) |
| No room for the terminal cells | should not arise: they are bounded by the greatest arity and belong to what is laid out before entry (A13/B11) |
| Planned stop at the call | wins at all three boundaries: the search comes after the call is over |
| Planned stop at a site further out | never reached: the visit doesn't come, so no effect |
| Allowance | refusal of the call comes first; it ends with `unreached` and a work stop. The search itself can't run out |
| 65th open call | the depth test comes under the hold of the call, so `stack guard`, not unmatched. Incomplete |

**Live record:** status `ok` (as for a result), balance zero, `owners_acquired` = `owners_released` with `backstop_releases` 0 and `held_before_close` 0, `blocks_allocated` = `blocks_freed` at the end, `records_published` = the count of lines, `stdout_transport` "ok". INFERENCE: the editions' pages don't speak of it; it follows from B06, B13 and `live.c`.

## One record by hand

B06's own example (contract 126), declarations a/1 and b/1: d(p) = let w = a.0(p) in f(w,w); only head (b.0(x), y) ⇒ x; p = 7.

- Grant [10,2]: entry 1, read 1, case 3+2 = [5,2], extension, read 1, read 1, call 1. Together [10,2]. **9 lines**: entry, local, case, let-extension, local, local, call, rule-selection (rule 0, position 1, depth 0, `different-tag`, expected ["b",1,0], observed ["a",1,0]), projection with arguments ["a.0(7)","a.0(7)"] and 2·3 = 6 accesses. The two arguments name the same value ["formed",1].
- Grant [9,2]: **9 lines** too: the call refused for work, `unreached`, projection `stop` axis work.

## Is the page silent anywhere?

On the record: **no**. Price, order, members, projection and exit are each fixed, and the lists of members are closed. Silent, and rightly so because no record shows it:

1. **The live record**, as said above.
2. **Which limit is told first** when both the storage for the line and the line's length fail: E4-e says that no order is fixed.
3. **How a build says that it lacks this part**: E4-g asks for an exit that is neither 0 nor 2 and no line. That is for missing *rows*; that it holds for an unmatched call too is INFERENCE.
4. One thing to be careful with, not silent: E4-e lets a build write `memory guard` "in place of the line of ... an event that has reached its FullHold". A `rule-selection` line is no event, so that exception must not be stretched to it.
