# The limit on what is alive, as an addition to the Lean text of edition 3

PROPOSED, all of it. Paths are below `reference/lean/E3/LoomE3/`. The Lean text read is the same at commits 8008f55 and ebdb76d. PAGE is the planned page (A-a to A-h) on `origin/one-page` with the fixes on `origin/reader`; later versions NOT compared.

**Answer: yes.** Four new files (661 lines) state the limit, prove erasure and leave every old file and theorem as it is. All compile. Only `LoomE3.lean` needs one more line, `import LoomE3.Alive.Examples`; without it check 3 fails.

## How the old text represents a run
- SOURCE Run.lean:220, 295, 313, 320, Total.lean:194: a step function (`plan`, `pay`, `step`), `Reach` as its closure, and `run` by recursion on a measure that falls. No fuel; `runFor` (Total.lean:253) has it, for computing.
- SOURCE Names/Named.lean:54, 276, Names/Run.lean:184-236: a second run on top, whose formed values carry the name k. `run_erase` (Names/Run.lean:457) drops the names. This is the pattern to follow, and it gives formed values their identity.
- SOURCE Named.lean:52, CHOICES 17: values are trees. Sharing is not stored, but names show it: equal name, equal value (`one_name_one_value`, Names/Faithful.lean:365). Shared values are walked again each time.
- SOURCE CHOICES 16: no activations. INFERENCE from Run.lean:182, 246-258: a state can't give A. (1) A paid call pushes no frame, so the borders between open calls are missing. (2) A call in last place drops the caller's bindings, which PAGE keeps for a call of another definition. (3) A definition by rules goes on with the rule's variables only; PAGE keeps the parameters too.
- SOURCE Run.lean:167-170, 241, 261: operands wait in `Frame.child`, in written order. There is no act of release, and none is needed: at every event that is checked, all operands are still in the state, as A-d asks.

## Designs
| Design | Verdict |
|---|---|
| In place: L inside `pay` | needs names and activations in Run.lean, which has neither; breaks most, see below |
| Function of the finished trace (`NEvent`) | INFERENCE: not enough. Events have operand names, but no environments, lets or ends of a call; it would replay the program |
| Function of one state | not enough, points (1) to (3) |
| **Wrapper: old state + list of open calls, updated by looking at each old step** | chosen, built |
| Own relation with owners, then a simulation proof | possible, but repeats all rows; the wrapper needs no simulation, since it calls `nstep` itself |

## What an in-place change would touch
SOURCE, definitions: `Axis` Run.lean:63, `Refusal` :70, `End` :120, `Config` :270, `pay` :295, `step` :313, `start` :329 · `NEnd` Names/Run.lean:68, `NConfig` :185, `npay` :213, `nstep` :232, `nstart` :238, `NEnd.erase` :255 · `Core` Names/Memory.lean:17 · `Decode` :476-511 (grant W, C) · Main.lean:101 (`endJson`).
SOURCE, measured by Lean: of 506 written theorems 220 rest on `pay`, 226 on `End`, 46 on `npay`, 64 on `NConfig`. So many must be proved again; not all would become false.
SOURCE, tried in copies: a new case in `End` stops Names/Run.lean:257, then Checks.lean:177, Names/Translate.lean:41, Main.lean:101. A stand-in third check in `pay` stops Allowance.lean:47, 80, 86, 87 (`step_up_go`, `step_up_stop`) and Names/Run.lean:416 (`pay_erase`); all files that import these are then blocked, their own errors NOT SEEN.
INFERENCE, statements that would be false or need L in them: `larger_allowance` Allowance.lean:155, `finishes_iff_covers` :290, `finishes_iff` :305 · `cut_iff_short` Refused.lean:243, `cut_axis` :279, `Behaves` :318 and what uses it (`Solves` Rules.lean:437) · `Computes` Rules.lean:28 and `Passes` Programs/Loop.lean:12 ("in any context": A depends on the context) · `first_unpaid` Loop.lean:243 · `core_decides` Names/Memory.lean:64 (the open calls belong to the core) · `run_erase`, if only the run with names has L.

## What the addition has
- **Cells.lean.** `NValue.cells`: digits, 1 + fields, 2. It equals the old `Key.cost` (Names/Paid.lean:17), and `plan_cost` (Paid.lean:80) had half the theorem. New: `plan_cells`, for every row the construction asked for is the size of what is formed, and 0 if nothing is; `plan_cells_pos`, it is above 0 exactly on the seven forming rows; `kth_forming_cells`, the same for committed events.
- **Count.lean.** `Activation`, `follow` (open calls after a step), `valuesAlive`, `openCells`, `growthOf`, `liveCheck`, `liveChecks` (the list for a run). Theorem `values_within_construction`: at every check the values alone are at most C (A-f.3).
- **Limit.lean.** `liveRun` with W, C, L. `lrun_limited`: it is the old run, or ends at the first check above L in a state of the old run, its events a beginning of the old ones. `limit_enough`: L ≥ the largest gives the old run and, without names, `outcome`. `limit_short`, `limit_one_less`: below it the run is refused. `largestAlive_enough`. Together A-f.1 at fixed W and C, for every schedule and every kind of end.
- **Examples.lean.** The six examples of A-f, computed by the kernel: all entries as on PAGE.

## Checks run
- Lean 4.34.0, commit 293d5d0c (the version of `lean-toolchain`). `release.lean-lang.org` is blocked here (403), so the archive is from GitHub's release page, SHA-256 caaa98356098c85dc0fcbbd28e1ec66f39eb6551829972b752ff20e1286b646b; not compared with a published digest. At most 2 threads.
- `lake build LoomE3.Alive.Examples`: passes. In a copy of the repository with the import line: `checks/build.py` passes (no warning; audit; kernel again on 37 files), `quotes.py`, `pins.py` pass. `compare.py`: 132 documents, 0 differences, exit 0. Old files byte for byte the same.
- Axioms (`#print axioms`): only propext, Quot.sound, and Classical.choice in some. No `sorry`, no `native_decide`.
- Against the Python counter `count.py` of the alive-reader delivery (written from PAGE by another author): each check's place, values, calls and growth, then the refusal at L = largest − 1 with what was paid. 56 starts of the fixed file, 26 of the shelf, 600 drawn programs: 682 runs, 14,383 checks, **0 differences**. 76 fixed starts have no run (grounds or refused documents).
- Planted: case size 3, and a tuple without its 1: Cells.lean no longer compiles (`cells_eq_cost`, `cells_named`). In Count.lean: a jump that opens a call, 63 differences; each last call a jump, 57; hidden parameters that keep no place, 16. The first two also fail an example.

## Open
- Not proved: that `follow` says what PAGE says (it rests on reading, the examples and the comparison); A-f.2 (independence of W and C); "between two events A never grows"; the bound of BOUND.md. Record (A-e), the printed list and the reader's grant L are not written.
- The files state **[Q1]** and **[Q2]** as PAGE does. Another answer changes `openCells`/`growthOf` or `ownersOf` in Count.lean; Limit.lean uses none of them by content and should stay.
- Edition with division: SOURCE larger-in-lean/DIVISION.md: one event forms three values. Then `plan_cells` must say the sum of their sizes. The rest was NOT tried on that text.
- One thing for the page: L is not a third component of the allowance pair. W and C add up along a run, L is a maximum; so "price", `Computes` and the loop lemma don't extend to it by adding a member.
