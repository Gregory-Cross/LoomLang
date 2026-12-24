# What I expected, and what the authors delivered

[BEFORE.md](BEFORE.md) was pushed (commit 8c221e8) before I opened a report, a page or a proof. Here the comparison. SOURCE unless marked.

## A, Proth's certificate (0595)

| I expected | Found |
|---|---|
| yes = the answer 1; it must mean n prime | so: `prothYes` (now `prothRun`), with `PrimeNat n` = "2 ≤ n and only 1 and n divide n", a definition of the E3 folder that the base's audit writes out |
| the inputs with a yes: four numbers, e ≥ 1, k odd, 0 < k < 2^e, n = k·2^e + 1, 0 < a < n, a^((n−1)/2) ≡ −1 | `Good`, word for word; `yes_iff_good` says exactly these get 1 |
| never none, never another value | true; not stated as such. `allowance_returns` says ∃ v; the audit now shows the formula for every value, and the answer 0 or 1 follows from `typedReturns` (INFERENCE) |
| price: a formula and a theorem that it suffices | more than I asked: `allowance x` for **every** value, exact (`allowance_unique`), not only an upper bound |
| completeness (every Proth prime has an a) | not proved; not claimed. Euler's criterion would give it; the page now says "half of all a work" |
| the condition: k < 2^e is enough with room; k odd not needed; 0 < a < n not needed; enough is k ≤ 2^e + 1 | the authors' hand proof uses k odd and k < 2^e, as their program does. **In Lean the proof never used k odd, 1 ≤ a or a < n** (unused-variable warnings). I generalised their `proth` to `0 < e, 0 < k, k < 2^e + 2, n = k·2^e + 1, witness`; it builds with three changed lines ([proofs/01-proth.patch](proofs/01-proth.patch)) |

The program keeps k odd and k < 2^e (PROPOSED to keep, below). What that loses: the primes with k = 2^e + 1, which have no other form, 7 (a = 3) and 73 among them; and a user who writes 17 as 2·2^3 + 1 gets 0.

**Lean: keep the program as it is.** Relaxing it to k ≤ 2^e + 1 and dropping "k odd" costs a new `gate`, its exact price proof (`gateCompute`, about 70 generated lines) and the page; it gains a handful of primes (7, 73, 4^e + 2^e + 1) and one user error. Revisit if someone wants 7 on the shelf. The form k odd, k < 2^e is the one in the literature, which helps a reader.

## B, binary equations (0596)

| I expected | Found |
|---|---|
| two yes: `linear.0` = has a solution, `linear.1` = has none | so, each by itself in `packed_run_sound` (now `rowsRun`): mode 0 ∧ yesSat ∧ `Solves` ∨ mode 1 ∧ yesUnsat ∧ `Inconsistent` |
| "solution" defined without the program | so: `RowsMath.dot` by `testBit`, no fold; the fold is proved equal to it |
| malformed input gives none, not false | so in the program; the authors' page and report say "refused" without saying which value. The page now says which |
| exact meaning (⟺) and completeness | **not proved**: one direction only. Nothing promises that a right w gets its yes, nor that every system without a solution has a w of kind 1 (true by elimination). Two concrete inputs get their yes (`exampleSat`, `exampleUnsat`), so the program isn't one that always rejects |
| allowance: a formula for every valid input | by hand only (ALLOWANCE.md of 0596); checked in [ALLOWANCE.md](ALLOWANCE.md) |

**Could the two kinds be mistaken for each other?**
- *By the theorem:* no. Each kind comes with its own mode and meaning; a statement "yes → solvable ∨ unsolvable" would be empty, and the audit now notices it (planted change "the two kinds of yes are run together").
- *By a reader:* yes, easily: in `truth` the case 0 is no, in `linear` it is a yes. The page says so in its first lines ("Here `.0` is a yes"); the fresh reader read both right.

## Smaller things found in comparing

- A's report: "200 and 300 both hit frozen 60 s cap". The 200-digit run completes on this machine in 52.9 s ([RUNS.md](RUNS.md)).
- A carried a definition `mul` that nothing calls. Removed; every price stays the same (proved prices recomputed by Lean, runs repeated).
- B's Lean files had 27 warnings, A's 7; the folder's check refuses any warning. Mended, not silenced.
