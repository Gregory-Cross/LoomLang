# Review of 0364: Loom's neighbours on one page

**Verdict: PASS WITH NITS.** Of 28 sentences that speak of other people's work, none was found false. 19 are true and fair, 5 mislead by what they leave out, 3 are out of date, and 1 gives advice that its link does not contain. Apply `0364-corrections.patch` before the page is shown to visitors: findings 1 and 2 concern the two neighbours closest to Loom.

What Loom says of itself is supported, and nothing is claimed as proved or checked that is not. The worked example is exact.

## Limits of this review, first
The network settings of this session block every outside page the author links except GitHub: lean-lang.org, cs.cmu.edu, docs.wasmtime.dev, eips.ethereum.org, rfc-editor.org, cakeml.org (also raml.co and reproducible-builds.org). I did not work around that. Instead:
- **R** = I read the project's own source on GitHub: Lean's manual source, Wasmtime's `config.rs` and `store.rs` (main 53.0.0-dev, also tags 40 to 52), the EIP-3155 and EIP-1 files, the README and gas code of execution-specs, CakeML's README and proof scripts, the ACL2 LRAT README, and an early draft (06) of the JCS text by its author.
- **S** = only excerpts returned by a web search. The LRAT paper, both RAML papers, the final RFC and both CakeML papers were **not opened by me**.

So the sentences marked S are supported by excerpts, not by a page I read. Section and page numbers in those papers are NOT CHECKED, except that a search excerpt gives §2.4 of the CakeML paper as "Top-level correctness theorem", which agrees with the page.

## Findings
1. **CakeML is described as of 2019, and the page drops what its own table says (medium).** Page §7: compiled code may stop early for lack of resources. The current theorem (`compiler/proofs/compilerProofScript.sml`, `compile_correct_safe_for_space`) removes that possibility for programs shown safe for space, following an OOPSLA 2020 paper on a verified space-cost semantics. The same delivery ships this fact in `corrected-0349/TABLE.md`, row L19, which also calls it "the closest proved form of Loom's rule". The comparison sentence then contrasts CakeML with "logical prices", as if CakeML had no cost semantics. Its authors would object.
2. **Ethereum's gas is missing (medium).** Page §4 compares only trace formats. Ethereum's rules also fix a price for each operation and refuse one that the remaining gas cannot pay (`charge_gas` in `forks/osaka/vm/gas.py`: raise `OutOfGasError` if `gas_left < amount`, before any subtraction). This is the nearest match among the seven for E3's prices, and `corrected-0349/REPORT.md` says so ("Closest overlap located"). A reader of the page would think that only Loom has this.
3. **EIP-3155 (small).** "Still at review stage (Last Call)" is literally the status in the file, but its deadline was 2025-03-01, and EIP-1 calls Last Call the *final* review window, typically 14 days. A search also showed a mirror that lists it as Stagnant; the project's own file does not say so.
4. **RAML is known here only from a 2012 prototype (small).** The 2017 version analyses OCaml, including higher-order programs. The page also leaves out that the bounds are polynomials.
5. **JCS (small).** "It uses double-precision numbers", set beside "E3 instead keeps natural numbers exact", hides that JCS provides for larger numbers: they go in strings. It is an informational RFC, which the page does not say.
6. **Lean (small).** The checker checks every theorem, not only terms "produced by its automation".
7. **LRAT (trivial).** A solver also reports that there is no solution. The page's sentence has it only searching for one.
8. **Advice attributed to EIP-3155 (small).** "Do not require identical raw trace bytes merely to establish matching operations" is a sound inference, but the proposal says no such thing.
9. **The source audit is not of the delivered page (small, about the report).** `SOURCE-AUDIT.md` binds page SHA-256 `2bda5592…`; the delivered page is `2e4e7229…`. The audit asked for a change and says that it was made. The audited text is not delivered, so nobody can check that this was the only difference. REPORT §6 should say it.

## Sentence table
Rating: OK = true and fair; GAP = true but misleading by omission; OLD = outdated; LINK = not in the link given. Letters a, b, c, d are the four sentences of each section in order.

| | Rating | Seen | Supporting passage |
|---|---|---|---|
| 1a small checker | GAP | R | "all theorems that can be proved in Lean are translated by the elaborator to a much smaller core type theory. The Lean kernel is a small, robust checker for this core theory" (External Kernels, opening) |
| 1b separate checkers, JSON lines | OK | R | "independently implemented kernels"; con-ron and lean4lean are each called "a port"; "newline-delimited JSON file that contains all the terms and definitions to be checked" |
| 1c, 1d | OK | R | Same page. Lean's authors would add programming to 1d |
| 2a what LRAT describes | GAP | S | Extends DRAT; a format for proofs of unsatisfiability |
| 2b hints, Coq and ACL2 | OK | S, R | "one in Coq … and one in ACL2"; ACL2 README: the format "provides hints to speed up unit propagation" |
| 2c, 2d | OK | S | Follow from 2b |
| 3a fuel, trap | OK | R | "When fuel runs out a trap is raised". Off by default, which the page omits |
| 3b configurable, imprecise at a trap | OK | R | "Fuel accounting is not precise when WebAssembly traps. Each call is still bounded by the fuel"; `operator_cost` "Configures the fuel cost of each WebAssembly operator". In tag 49 the imprecision text is absent, in 51 and 52 it is there |
| 3c, 3d | OK | R | 3c says expressly that others could do the same: fair |
| 4a Python reference, fixtures | OK | R | "executable Python reference implementation … tests generate fixtures that can be used to validate execution client implementations" |
| 4b EIP-3155 | OLD | R | `status: Last Call`, `last-call-deadline: 2025-03-01`; `gas` and `gasCost` are required fields |
| 4c comparison | GAP | R | "Clients SHOULD output the fields in the same order"; optional fields listed. Gas omitted (finding 2) |
| 4d advice | LINK | R | Not in the proposal |
| 5a infers bounds | OK | S | "automatically computes polynomial resource bounds for first-order functional programs" |
| 5b metrics, may fail | OLD | S | Steps, heap and ticks confirmed by excerpt. "Can fail" not seen by me; the author's table quotes p. 5 |
| 5c, 5d | OK | S | A bound is not a measured cost: fair |
| 6a hashing, signing | OK | S, R | "canonical form"; hashing and signing named as the purpose |
| 6b doubles, UTF-16 | GAP | S, R | "arrays of UTF-16 code units"; numbers outside double precision go in strings (draft 06 appendix) |
| 6c, 6d | OK | R | The RFC itself says that UTF-8 order would differ |
| 7a verified compiler | OK | R | "a verified implementation of a significant subset of Standard ML" |
| 7b early stop | OLD | R, S | `extend_with_resource_limit`: adds `Terminate Resource_limit_hit io_list` with `io_list` a prefix. Correct, but see finding 1 |
| 7c comparison | GAP | R | Finding 1 |
| 7d | OK | R | |

## Loom about itself
| Claim | Result |
|---|---|
| Unfinished, partial, no proved theorems | Supported: README "Status"; DESIGN.md §14 "Nothing is proved in Loom" |
| 32 work and 3 construction; (32,3) returns 5; (31,3) stops with 3 paid | **Run here, exact.** Also (32,2) stops for construction with 3 paid |
| Equal data is charged again | **Run:** adding twice pays (63,6); the second result is recorded `interned: true` and paid in full |
| Discarded data are not refunded | Supported by reading: E3 has no crediting rule. The word itself is in DESIGN.md §15 as `[proposed]`, not in E3 |
| Exact naturals, UTF-8 key order | **Run:** 9007199254740993 + 3 is exact; keys U+E000 and U+10000 come in UTF-8 order (UTF-16 order is the reverse) |
| "specifies exact record bytes"; agreement "is a goal, not a completed proof" | Supported (E3-d byte convention, E3-e). Carefully worded; "hand example, not a new run" is honest |
| SkeinLab aim | Supported: README |

`python3 check_example.py <evaluator folder>` runs 210 grants (35 by 6): 192 stops for work, 9 stops for construction, 9 returns, 0 differences from the prices. Four planted wrong prices are each noticed (15, 12, 12 and 9 differences). Output in `results.txt`.

## Proposals and corrected-0349
- No proposal rests on a wrong reading of a neighbour.
- **Proposal 1** borrows less from LRAT than it suggests. LRAT pays because checking is far cheaper than searching. Checking a Loom step means computing it again, so what is gained is independence, not speed. It also lists a second implementation as missing, without naming the playground, which the README calls a second evaluator and which already computes prices (not the full record).
- **Proposal 3** names RAML, but its two pilot fragments have no recursion. Adding up intervals suffices, and nothing of RAML's method is tested. CakeML's space-cost semantics is the better model for a bound tied to a proof.
- **corrected-0349 is faithful:** undoing `APPLIED-CORRECTION.diff` on the four files gives exactly the four "before" hashes. Rows L11, L18 and L19, the quoted sentences in L06, L20 and L22, and the 200, 38 and 37 of the playground agree with the sources on GitHub. Example A's deficits (1,1) were reproduced with grant (31,2). The other rows were NOT CHECKED again.
- **REPORT.md** does not claim more than was done, apart from finding 9. It says openly that the readers were simulated.

## The two texts
- `0364-corrections.patch`: corrections only, passes `git apply --check`. The page grows from 984 to 1,130 words (all words, link list included).
- `NEIGHBOURS-SHORT.md`: same facts with all corrections, 649 words against 984 (without the link lists 619 against 962). Every neighbour's row keeps its links. The SOURCE and INFERENCE labels became one sentence at the top.
- Four links are new to both. I read two of them, the CakeML theorem file and the gas file. The 2017 RAML paper and the 2020 CakeML paper I know **only from search excerpts: open them before publishing**, then replace the words "search excerpts only" in the patched page by the date.

## Tests to add
Record for each outside link the status or version it showed: EIP status and deadline, Wasmtime version, date of the paper. Recheck when the page changes. Pin the EIP, Wasmtime, gas and CakeML links to a commit or version; they move. Let the audit bind the hash of the delivered page. Add a reader who knows the neighbour, with one question: would its authors sign this sentence?

## Against my expectation
I expected a false status for EIP-3155: wrong, it is right as written. I expected Wasmtime's "imprecise" to be overstated: wrong, it is nearly the project's own wording. The gas, RAML and JCS gaps were expected. The CakeML one I had only half foreseen.

**NOT RUN:** any outside tool; the author's `check-editorial.py`; the papers' full texts; the Reproducible Builds page (a search excerpt agrees with its use in the proposals).
