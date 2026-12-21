# SEALED — Card 0154: direct substitution preserves values, not metered behaviour

**INFERENCE from the finite author check.** All 108 pairs return the same value when both finish. None has the same total or ordered payments: the direct-substitution source spends less in 72 cases and more in 36. The first location-only discrepancy is at budget **1**, before either source has paid a call; at budget **2** one source can return while the other stops. The two models agreed on all 1,616 budget pairs and all five controls exposed their planted changes. This is desk evidence, not a native compiler run, a price decision or an inlining recommendation.

## Sources and premise

**SOURCE (LoomLang `554bea9417426cbcedfb2d0117e2b274058d5a66`).**

| Path and lines | Fact used |
|---|---|
| `compiler/src/checker.mli:1–16,47–58`; `compiler/EVALUATOR.md:7–13` | Admitted forms carry an original span. The checked term uses literal values, local slot zero, ordered tuples, binary primitive tags and a named call at a fixed definition index. The checked entry and the callee are distinct definitions. |
| `compiler/src/eval.ml:25–32,39–67,77–100` | Entry is owned by the selected definition and has no path/offset; the body starts at an empty path; written children extend the path. A named call first visits its argument in the caller, pays at the caller's call site, then enters the callee at a fresh root. Each body's return belongs to that body's root. |
| `compiler/src/eval.ml:68–92`; `compiler/EVALUATOR.md:19–30` | Tuples and primitives visit all operands in order, at their real locations, before the enclosing quote; a shortfall at a child is not remapped to the enclosing site. Tuple construction follows payment. |
| `compiler/METER.md:3,7–26`; `compiler/src/meter.ml:34–57,64–104` | The provisional invoice is four exact components `A,R,T,W` with unit weights. Entry, read, literal and call each cost one; return is a reached event with a **zero invoice**, not absent. Numeric operands use natural bit widths (`ell(0)=1`); tuple/builtin-none part is one, independent of nesting or sharing. |
| `compiler/PRIMITIVES.md:7–24`; `compiler/src/primitives.ml:6–19` | Exact add/mul, truncated sub, and paid builtin none when either operand is nonnatural. The event still names its primitive in the wrong-kind case. |
| `compiler/METER.md:28–42`; `compiler/src/meter.ml:117–148` | The known invoice is tested before semantic construction. Failure is `fuel.insufficient`, retaining the prior debit, remaining balance, actual event/location and zero failed-operation debit. Earlier payments stand; an affordable zero invoice invokes its continuation too. |

**INFERENCE (assumptions).** Only the requested ASCII unary sources are in scope. Each begins with `def main[x]=…` and LF, then the unchanged written `def f[t]=B` and LF; the absolute offset of that second definition may move when the first line changes length. Select `main`, assume both forms admitted, prepare input and literals before the measured run, and use exact naturals without host faults. The checked-layout comparison derives the forms under that premise; it does not assert reader acceptance by experiment. The raw observation is the modeled Eval result or first Meter stop plus the meter accounting snapshot. The second projection erases **only** the failed event's definition, child path and starting byte offset. It keeps the typed event, four invoice components, cost, prior debit, balance, returned value or cause. This is not a claim about serialization in an unlisted driver.

## Why the value agrees and the payments differ

**INFERENCE.** Let $v$ be the pure value of argument $A$ in the caller and $r$ the number of local reads of $t$ in $B$. Mathematical evaluation of $B$ in the environment `t ↦ v` equals evaluation after capture-avoiding replacement of each such read by $A$: induction on the finite literal/read/tuple/primitive grammar gives the same operands and hence the same deterministic result at every unchanged constructor or arithmetic operation. This applies to tuples and builtin none, not only to naturals. It assumes available terminating, effect-free mathematical evaluations; it does not prove agreement of funded execution or arbitrary Loom transformations.

**INFERENCE.** Write $p$ for the argument's complete cost and $q$ for the callee body's complete cost with its paid local reads. The written call costs $1+p+1+q$ including entry and the call invoice. Replacement costs $1+q+r(p-1)$ because each replacement deletes a one-unit read and inserts a fresh $A$, while every unchanged quote sees identical values. Returns contribute events but zero fuel. Hence substitution minus original is $(r-1)p-r-1$. When $r=0$ the written call still evaluates $A$. When $r>1$, repeated equal results do not waive the new written occurrences' payments. This accounting identity depends on the stated structures and tariff, not on the finite input values. The split 72/36 and absence of equal totals are finite-panel conclusions.

| Argument (A) | (p) at 0 | (p) at 7 | (p) at $2^{30}$ |
|---|---:|---:|---:|
| `x` | 1 | 1 | 1 |
| `7` | 1 | 1 | 1 |
| `add[x,1]` | 7 | 13 | 97 |
| `tuple[x,x]` | 7 | 11 | 67 |
| `sub[0,x]` | 6 | 10 | 66 |
| `mul[tuple[],x]` | 5 | 7 | 35 |

**INFERENCE (measured).** Totals differ by −98 through +190 at the extremes. All 108 complete component sequences differ, both with and without event names; removing free events still leaves different ordered positive payments in all 108 pairs. Fifteen cases return builtin none itself, with further tuples containing it. The packet distinguishes that ordinary returned value from a shortfall and from absence of a result. Frozen predictions were retained as written: the line about a free return means a **zero** invoice, not an absent invoice.

## Stops and smallest witnesses

**INFERENCE (measured).** Of 1,616 paired budget checkpoints, 1,508 differ under the raw observation and 1,145 differ ignoring only locations. The other 363 raw differences are location-only; 336 of those precede any paid call. There are 404 one-side-only completions (192 only inline, 212 only original). Both arms finish at 216 checkpoints; all these agree on the value while used and remaining fuel differ. The internal **paid** trace differs at 1,400 checkpoints. In this panel no paid-prefix difference survives *only* internally with an identical raw outcome; a projected-equal pair can nevertheless have different unpaid locations.

| Difference class | Minimum budget | Witness at input 0 |
|---|---:|---|
| Indistinguishable entry refusal | 0 | Both blocks: one-unit entry, no expression location, used 0, balance 0. |
| Location only, before call payment | 1 | (A=x, B=t): both next events are one-unit variable reads after entry, used 1, balance 0 and failed debit 0. Original def 0, path `[0]`, byte 14; inline def 0, path `[]`, byte 12. |
| Typed event differs without location | 1 | (A=x, B=0): unpaid variable versus unpaid literal, both cost one. |
| Four-component invoice differs without changing the scalar price | 1 | (A=`mul[tuple[],x]`, B=0): unpaid empty tuple `(0,1,0,0)` versus unpaid literal `(0,0,0,1)`. |
| Only inline returns | 2 | (A=x, B=0): original has paid entry and read; it cannot pay the call. Inline has paid entry and literal and returns 0. |
| Callee ownership becomes visible | 3 | (A=x, B=`tuple[t,t]`): original unpaid var in definition 1, path `[0]`, byte 32. Inline unpaid tuple in definition 0, path `[]`, byte 12. |
| Both return yet accounting differs | 4 | (A=x, B=0): values 0, used 4 versus 2 and remaining 0 versus 2. |
| Only original returns | 12 | (A=`mul[tuple[],x]`, B=`add[t,t]`): original returns none; inline has spent 11 on entry and two arguments and cannot pay wrong-kind add's invoice of 3. |

**INFERENCE (minimality).** A fixed arm's first unpaid event is constant on each interval between positive cumulative costs of its unbounded trace, including any preceding free events. The event record and used fuel are fixed there, and the two remaining balances differ precisely when their debits differ. Thus each reported difference predicate and equality is constant between successive thresholds; zero plus checked $C-1,C,C+1$ covers every interval's start and edges. This warrants the minimum budgets for these sources and the registered classes, not frequency claims over unsampled budgets or unrelated programs. `MINIMA.tsv` lists all nonempty classes; `WITNESSES.tsv` gives one row per source/input pair. Each stop row binds a trace index to an explicit location and invoice and records its own used, remaining and failed-operation debit.

## Replay and controls

**INFERENCE (executed).** The direct model byte-parses actual ASCII source and attempts payment before each callback. Its source-transcribed selectors were validated against the sealed textual price table. A second implementation emits from independent term specifications, separately reconstructs offsets and definition/child ownership, independently interprets mathematical values and uses the documented price equations and prefix replay. They agreed on 36 paired layouts, 108 paired full results/traces, and 3,232 separately budgeted arm runs; maximum 13 attempted events and 28 modeled value nodes (counts include prepared values and unfolded construction results conservatively). Caps were 64 events, 50,000 paired budgets, 256 value nodes and 1 GiB per serial check. No cap reached. The packet-only replay independently verifies event offsets and budget rows without importing either model.

| Planted change (desk model only) | Distinguishing arm and budget | Earliest observed defect in the control |
|---|---|---|
| Skip an unused argument | Original `A=x,B=0`, 1 | Falsely blames call instead of unpaid variable. |
| Charge repeated argument only once | Inline `A=add[x,1],B=tuple[t,t],x=7`, 14 | Falsely advances to the enclosing tuple; second copy's read is still unpaid. |
| Drop the call debit, retain the event | Original `A=x,B=t`, 2 | Falsely enters definition 1 rather than stopping at the call. |
| Charge call ahead of argument | Original `A=x,B=t`, 1 | Same imminent cost, wrong failed event and site. |
| Blame unpaid child on enclosing application | Original `A=x,B=t`, 1 | Event and payment unchanged, path/offset wrongly replaced by enclosing call's. |

**SOURCE (packet).** `PREDICTIONS.md` predates the models' first run; `RUN_LOG.txt` has clocks, tool versions, limits, exact commands and outputs. `SUBSTITUTION.json` records both texts, checked nodes, typed traces, threshold lists, trial and control records. `check_substitution.py` can regenerate or replay; `audit_packet.py` can replay the packet by itself. Neither imports or executes Loom code. The optional public-input check hashes only the listed inputs and reads the meter table as text. For replay in the delivery folder: `ulimit -v 1048576; python -B check_substitution.py --check; python -B audit_packet.py SUBSTITUTION.json`.

**PROPOSED.** Preserve the budget-1 variable-location witness beside the unused-argument witness and the repeated expensive argument witness in future exact-observation experiments. A value-only check, an invoice-total comparison and a first-stop check answer different questions. No tariff, compilation policy or optimized implementation is proposed.
