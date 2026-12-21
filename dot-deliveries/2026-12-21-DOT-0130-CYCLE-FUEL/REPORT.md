# 0130 · First unpaid event in unary call cycles

**Verdict: DESK PASS, 195/195 exact comparisons.** Under the pinned evaluator and its provisional meter, the payment sequence starts with one external Entry and then alternates Variable, Call. Pay each Call at the caller before entering its target. The quotient/remainder formula agreed with the bounded iterative model for all three entry selections and budgets 0–64, including zero. No Loom, OCaml or native execution was run.

## Premise and source basis

**SOURCE.** Six public files were verified byte for byte against their expected SHA-256 at LoomLang commit `928720a550f0a51cc93b88a417163b16562f5a94`. See [INPUT_BINDINGS.json](INPUT_BINDINGS.json) and [SOURCE-VERIFY.log](SOURCE-VERIFY.log). Line numbers below refer to that commit. Other filenames mentioned by these sources were not consulted.

| Boundary | Operative source and consequence |
|---|---|
| Checked input | `compiler/EVALUATOR.md` lines 3–13: one supplied natural, selected entry, fixed indices and source positions. `compiler/src/checker.mli` lines 3–16, 47–58: a checked body has an expression span and a fixed-index `Call`; the program exposes its selected index and definition lookup. Admission of the strings is a premise here, not a result. |
| External Entry | `compiler/src/eval.ml` lines 39–49 and 94–100; `compiler/src/eval.mli` lines 20–26: the input is prepared before the entry attempt. `on_entry_attempt` runs once even if Entry is unpaid. Entry is charged with selected definition and no expression path or offset. Only its success enters the first body. |
| Variable, Call and target | `compiler/src/eval.ml` lines 1–5, 25–32, 42–49, 55–67 and 77–85: the root path is present and empty, the argument path extends it with 0, and the expression location carries the activation's definition and starting byte offset. The local pays before yielding its argument. The waiting Call carries the caller's location and target; payment precedes `enter target value rest`. `compiler/EVALUATOR.md` lines 13 and 17–26 corroborate both boundaries. |
| Invoice and stop | `compiler/src/meter.ml` lines 9–22, 32–39, 47–52 and 64–81 give the invoice and structural rows; lines 106–119 and 121–148 give fresh accounting, `fuel.insufficient`, zero failed debit on the old balance, and payment before continuation. `compiler/METER.md` lines 3, 9–17, 24, 28–34 and 38–42 give the same provisional tariff and accounting distinction. The owner has not adopted these prices. |

## Byte binding and proof

**INFERENCE.** Each fixture is ASCII with LF after each definition. Offsets are zero-based byte indices in each complete file. The selections are self/f, mutual/f and mutual/g. The assumed input is already prepared: 7 in the natural sort's carrier. Passing the obtained 7 changes neither its value nor this structural invoice.

| Fixture bytes, with `\n` denoting one LF | Definition index | Target index | Call root `[]` | Bound read `[0]` |
|---|---:|---:|---:|---:|
| `def f[x]=f[x]\n` | 0 (`f`) | 0 | 9 | 11 |
| `def f[x]=g[x]\ndef g[y]=f[y]\n`, first definition | 0 (`f`) | 1 | 9 | 11 |
| Same two-definition file, second definition (starts at byte 14) | 1 (`g`) | 0 | 23 | 25 |

**INFERENCE.** Let `b` be the initial budget. For `b=0` the first unpaid event is Entry at the selected definition; path and offset are absent, successful calls are 0, and used and remaining are both 0. JSON represents absence as `null`. It represents a body root as `[]`, with its actual byte offset.

For `b>0`, pay Entry, then set `(q,r) = divmod(b-1, 2)`. Each complete Variable→Call pair advances to the fixed target once and passes the same argument. At the start of a pair the active definition is 0 in the self loop, or `entry_index XOR (q mod 2)` after `q` pairs in the mutual loop. In particular the mutual phases are opposite for its two selections. Then:

| Remainder | First unpaid event | Definition | Path | Offset |
|---|---|---|---|---|
| `r=0` | Variable | after `q` paid calls | `[0]` | 11 in definition 0, 25 in definition 1 |
| `r=1` | Call | after `q` paid calls, still the caller | `[]` | 9 in definition 0, 23 in definition 1 |

The successful calls total `q`; successful reads total `q+r`. Entry, Variable and Call each have invoice `(A,R,T,W; total) = (0,0,0,1;1)`. Thus for positive `b`, used is `1+2q+r=b` and remaining is 0. For all budgets the first unpaid attempt is number `b+1` with cause `fuel.insufficient`, failed debit 0 and no later attempts. These calls never reach the external-entry code again. The value delivered by a local read meets a CallArgument frame before a ReturnBody frame. A paid call starts another call body rather than delivering a body result back to a ReturnBody frame. Induction over the paid pairs rules out a Return before the first failure on these prefixes; no assertion about frame size, host limits or other termination behavior follows.

Here `E_i` has absent path and offset, `V_i@n` is Variable at `[0]`, and `C_i@n` is Call at `[]`. Subscript `i` is the definition index, `n` the byte offset. All rows use their entire budget without a failed debit.

| Budget | Self / f | Mutual / f | Mutual / g | Successful calls (each) |
|---:|---|---|---|---:|
| 0 | E₀ | E₀ | E₁ | 0 |
| 1 | V₀@11 | V₀@11 | V₁@25 | 0 |
| 2 | C₀@9 | C₀@9 | C₁@23 | 0 |
| 3 | V₀@11 | V₁@25 | V₀@11 | 1 |
| 4 | C₀@9 | C₁@23 | C₀@9 | 1 |
| 5 | V₀@11 | V₀@11 | V₁@25 | 2 |
| 64 | C₀@9 | C₁@23 | C₀@9 | 31 |

## Bounded results and distinguishing controls

**INFERENCE, executed author evidence.** [PREDICTIONS.md](PREDICTIONS.md) was frozen and hashed before execution. The formula uses a hand-bound index and offset table. [check_cycles.py](check_cycles.py) separately binds the exact byte strings with a restricted matcher, then models payment and explicit argument/return continuations without using parity or the oracle's location table. Each paid boundary checks conservation. All 195 actual first stops match the formula including location, invoice, accounting, call count and absent fields in [CYCLES.json](CYCLES.json). The output reproduced byte for byte in a second serial run.

- Baseline: 195 stops, 6,435 attempts, 6,240 paid attempts, 2,976 completed calls, 0 Returns, 0 failed debit. First unpaid events: 3 Entry, 96 Variable, 96 Call. Maximum per run: 65 attempts out of the limit of 132.
- Controls: 780 additional stop records (four changes × three selections × 65 budgets), each compared with the corresponding baseline. No capped or missing runs and no returns in either campaign. The checker also limits administrative transitions to 400 per run. Runs were serial with a 1 GiB virtual-memory ceiling.

Earliest differing rows below compare first unpaid locations; [CYCLES.json](CYCLES.json) retains both complete records. A dash means no difference in budgets 0–64 for that start. Each variant is a hypothetical change to the desk model, not an allegation about the pinned evaluator.

| Variant | Self / f | Mutual / f | Mutual / g | Differing rows in that order |
|---|---|---|---|---|
| Charge another Entry before each paid call's target body | 3: V₀@11 → E₀ | 3: V₁@25 → E₁ | 3: V₀@11 → E₀ | 62, 62, 62 |
| Switch definition before paying Call, retaining the caller's path and offset in the report | — | 2: C₀@9 → C₁@9 | 2: C₁@23 → C₀@23 | 0, 32, 32 |
| Skip the charge on a repeat of the same written read (same definition and site), still yielding the current argument | 3: V₀@11 → C₀@9 | 5: V₀@11 → C₀@9 | 5: V₁@25 → C₁@23 | 62, 60, 60 |
| Suppress a self-call invoice, still entering the target body | 2: C₀@9 → V₀@11 | — | — | 63, 0, 0 |

The early-switch mutant isolates visible misattribution: a premature internal change that preserves the captured caller location and is otherwise unobservable is not separated by this control. A repeated read is the same written occurrence across activations, not any occurrence that happens to read the same 7. Unchanged definition identity masks the early-switch control in a self loop; neither edge of the mutual loop is a self-call.

**PROPOSED.** An independent reviewer can count offsets from the raw fixture bytes and write a fresh bounded check of all 195 reported failures without running this author's checker. The first separating boundaries to inspect are budget zero for absence, budget 2 for attribution and the self-call fee, budget 3 for the return to a written read in the self loop, and budget 5 for recurrence at a mutual written site. Confirm that reviewer’s independence and availability before routing.

**Limits.** The tariff remains provisional. Admission, reader-span conformance, report serialization by the production tool, host resource behavior, compiler execution and independent review were not run. The checker and JSON establish finite agreement between the two author calculations, not implementation conformance or installation acceptance. [COMMANDS.md](COMMANDS.md) and [RUN.log](RUN.log) give versions, commands, UTC times and limits.
