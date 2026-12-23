# The five proved programs: check of the definition, joined patch, faults

**Verdict: PASS. `PROOFS.patch` can be installed on main dcb7e1195994d6e46c964d49a40f652890a6df68.** It joins the two reviewed patches, the first reader's corrections as far as they are right, and additions of mine (section 2), which nobody but me has read yet: they need a second reader before installation (PROPOSED).
SOURCE = seen in a file or log here; INFERENCE = argued; PROPOSED = for a decision.

## 1 · `Behaves` beside MEANING.md

MEANING.md was written first; its hash and time are in `checks/meaning-hash.txt`, and it wasn't changed since.

SOURCE. `Behaves P σ x e p` says of one program, schedule and input: for every allowance k there is exactly one outcome; if k covers p in both kinds, the end is e, the events cost p, and k − p is left; if not, the run is refused, for a kind in which k lies below p. `Returns P x v p` is this with the end "returned v" and no interruption.

| Asked in MEANING.md | Said by the first patch | After the joined patch |
|---|---|---|
| 1 all allowances, f and p fixed before | yes | yes |
| 2 the end is named | yes, by `Returns` | yes |
| 3 the run exists, once | yes, inside the statement | yes, also as `behaves_iff` for the computed outcome |
| 4 exact price, entry included, rest left | yes | yes |
| 5 too little is refused | yes, with the kind | yes |
| 6 program and input are let in | **no**, only separate lemmas for two programs | yes, in `Solves`, for all five |
| 7 no interruption, said so | yes, in `Returns` | yes |
| 8 other inputs | theorems for two programs, silent that Loom refuses some of these inputs | the same, and said |
| 9 the set of inputs isn't empty | the reader must look | in `Solves` |
| 10 f and p independent of the program | to be looked at | looked at, below |
| 11 no limits of a machine | README | README |
| 12 only one value and price | proved, `Behaves.unique` | the same |
| 13 refutable | seven wrong versions | these, and `checks/Wrong.lean` |

**The one real gap was 6.** SOURCE `checks/Wrong.lean`, `operand_returns`: a program with an analysis as operand of `length` is `admitted` and satisfies `Returns`, yet the edition refuses it before entry, and so does the evaluator (exit 2). For the two programs the first author had proved `enters` beside the claim, but no statement joined them. `Solves P enc f p` does: there is an input; for every a the edition lets P in with `enc a` (`Program.enters`), and `Returns P (enc a) (f a) (p a)`. This is the statement "on every input". `Parity`, `TupleSum`, `Sum`, `Gcd`, `Search` each have it as `solves`.

What `Behaves` allows and a reader may not expect (SOURCE, proved): it can hold with the end `malformed` (`unbound_behaves`), which no `Returns` is; and with an interruption under the hold no e and p fit (an example in `LoomE3/Checks.lean`). Neither touches `Returns` or `Solves`.

f and p, looked at (point 10): the values are n % 2, `List.sum`, `sumTo` (with 2·sumTo n = n(n+1) proved), `Nat.gcd`, `List.idxOf?`: all said without the program. The prices of parity are a formula in n. The other four are recursions beside the program; only the one of the tuple has a proved bound. The codings are the naturals themselves, tuples, and `encode` for lists.

**How much of the definition carries weight** (`checks/Weaker.lean`, proved): `Returns P x v p` follows from a single fact, that with the allowance p itself P returns v and pays p (`core`). So dropping "exactly one", what is left, or all on short allowances loses nothing. Loss begins only if the value isn't named (then a constant passes for n ↦ n), or if both the exact price and the sentence on short allowances go (then every higher price passes).

## 2 · How it was joined

- **Place.** `reference/lean/E3/LoomE3/Programs/`, where three proved programs stand already. New: `Parity`, `ParityWrong`, `TupleSum`, `TupleSumWrong`, and `Lemmas` (what the second patch leaves of `General.lean`). The three lines of `Examples.lean` became `solves` in `Sum`, `Gcd`, `Search`. The proofs are the author's; import lines, some comments and headings changed. No new library, no change of `lakefile.toml`. The author's `check.py` is replaced by the folder's own checks, `evaluate.py` stays outside.
- **Added.** `Solves`; `behaves_iff`; `Search.fails_whole`; in `Checks.lean` the claims written out in full, prices reckoned by hand, `enters` for each of its parts, and the hold example.
- **Checks.** `Audit.lean` names the new theorems and reads the five programs from `checks/programs.jsonl`: each document is the program of its theorem, sites included. `build.py` also gives all theorems to `leanchecker`, since the audit doesn't see a theorem that was added past the kernel. `faults.py` has seven more faults.

First reader's corrections:

| Correction | Taken? |
|---|---|
| The comment at `Behaves`: not every interrupted run has such a summary | yes, in other words; now also proved |
| THEOREMS.md: "All this holds for every schedule" is too broad; unfinished ends have no price | yes, reworded |
| README: a `Returns` claim doesn't show that the input is let in | the point is right, and answered by `Solves`; the sentence in "Standing" is therefore left out |
| README: "a *resolved* program" | no: the folder's `Program` is resolved by definition, and README says so |
| "Never satisfied by a cut" and the note on `Price` | no change needed |

SOURCE: the first reader's `WRONG-PROGRAMS.lean`, never built there, builds here as it stands, without an error.

## 3 · Build, axioms, trust

SOURCE `checks/checks-clean.log`: clean export of dcb7e119, patch applied with `git apply`, then all four checks: 150 quotations, pins, build from nothing without a warning, 1260 theorems, 132 documents without a difference, against the stored answers and against the evaluator of today.

**Lean** 4.34.0, commit 293d5d0c0c3f3dded4688b3ccd6a33939ac5102b, was built here from the public source of the tag, since the release archive couldn't be fetched. The build used the system's own cadical (1.7.3) and C compiler in place of the bundled ones, and a stub that always fails for leantar, which only serves lake's cache. Nothing here uses cadical. It is thus not the released binary.

| Theorem | Axioms |
|---|---|
| `solves` of all five, `Search.fails_whole`, `not_a_number`, `not_all_numbers`, `not_a_tuple`, `price_bound`, `fullPrice_sum`, `construction_closed`, `work_bound` | propext, Classical.choice, Quot.sound |
| `behaves_of_price`, `behaves_of_finished`, `cut_iff_short`, `cut_axis`, the wrong versions | the same three |
| `behaves_iff`, `Behaves.unique`, `run_exactly_one` | propext, Quot.sound |
| `runFor_ends` | propext |

Full list: `checks/axioms.log`. No `sorry`, no `native_decide`, no added axiom; the reviewer's own walk through all constants (`trust-tail.log`) finds nothing `unsafe`, `extern`, `implemented_by`, `csimp` or opaque in the 30 modules. `leanchecker` passes on the 30 files, and with `--fresh` on everything down to Lean's core. No definition makes a claim empty: `Solves` has a member in its set, the run exists inside `Returns`, and the evaluator reaches the same ends.

**Evaluator** (`checks/compare_proved.log`), built with OCaml 4.14.1 from today's sources. `checks/Write.lean` writes the programs, inputs, ends and prices from the very terms of the theorems; 251 inputs over all five programs, 1939 runs at, above and below the price: 0 differences. Three planted errors were found, in 8 runs (`compare_proved-plant.log`). The author's `evaluate.py`: 456 documents, 0 differences.

## 4 · Wrong programs (`checks/Wrong.lean`, all proved)

The claim: on every n return n + 1 at the price of one sum. The right program satisfies it.

| Program | Proved |
|---|---|
| always 1 (right on 0) | not the claim, and with no other price either |
| right value, one read more | not the claim; its true price is proved |
| right on all n but 1, where it calls itself for ever | refused with every allowance on 1, so it solves nothing on all naturals, whatever values and prices are claimed |
| Search on a number for a list: fails, no rule matches | returns nothing, at no price |
| an analysis as operand: refused by Loom | satisfies `Returns`, not `Solves` |

## 5 · Planted faults (`checks/plant.log`; the folder's own in `checks/faults.log`)

Each fault in a copy of the clean tree; the control passes. Of 36 faults 35 are noticed. The folder's list: 34 of 34 noticed.

| Where | Planted | Noticed by |
|---|---|---|
| definition | any end instead of e; at most p; nothing on what is left; only k = p; not "exactly one"; any kind; `Returns` at some price; `Solves` without `enters`, without a member, for some input | build |
| definition | `enters` without the input, without the screen | build |
| definition | entry free; a refusal reports one more unit of work | build |
| definition | visits counted from 2 | build (an example in `Checks.lean`) and compare |
| definition | a sum costs 3p | build (the bound of the tuple sum) and compare |
| program | 0 for 1; sum from the second field; gcd wrong | build |
| program | one name for two sites; another definition name | build, only by the comparison with the document |
| claim | other remainder; price without entry; coding that sends all n to 0; gcd only on pairs (a, a); impossible hypothesis; bound 1 too large or small; right program listed as wrong | build |
| trust | a proof left out; compiler trusted | build (audit) |
| trust | false theorem past the kernel | build (leanchecker), not by the audit |
| text | THEOREMS.md gives 27 for 28 | **not noticed** |

Most changes of a definition break the build only because a proof no longer has the right shape. Whoever weakens a definition and mends the proofs gets further. So these matter most:

| Weakening that went unnoticed | Before | Now |
|---|---|---|
| `enters` passes every program at the screen, written so that proofs go through | not noticed by any check, also with `Solves` in place | `Checks.lean` |
| what is left is dropped and the one proof mended (first patch) | not noticed; harmless, by section 1 | `behaves_iff`, and `Checks.lean` |
| `Gcd.solves` only for equal numbers; impossible hypothesis in `not_a_tuple`; looser bound | not noticed | `Checks.lean`, claims word for word |
| false theorem past the kernel | not noticed by the folder's checks | `leanchecker` in `build.py` |

Still open: whoever changes a definition, its proofs **and** `Checks.lean` together passes everything; only a reader sees that. The sentences and formulas of THEOREMS.md and README.md aren't compared with the Lean text by any check.

## 6 · NOT RUN

- The released Lean binary; a kernel in another language.
- The author's `check.py` and `Audit.lean` in their old folder: their places have moved.
- The recorded Windows image of the evaluator; the linked-exact observer in the comparison of the 251 inputs (`compare.py` has it for 132 documents); schedules with an interruption for the five programs.
- Naturals above 4097 for parity, run to their end on the evaluator here.
- PAGE.md of the program folder and the other reviews there: not part of this patch.
- A second reader for the additions of section 2.

## 7 · To repeat

    git apply PROOFS.patch                       on a clean dcb7e119, with Lean 4.34.0 and Python 3 on PATH
    cd reference/lean/E3; python3 -B checks/build.py --fresh; lake build
    python3 -B checks/quotes.py; python3 -B checks/pins.py; python3 -B checks/compare.py; python3 -B checks/faults.py
    lake env lean CHECKS/Axioms.lean             also Wrong.lean and Weaker.lean
    lake env lean --run CHECKS/Write.lean > claims.jsonl
    python3 -B checks/build_reference.py OUT     then python3 -B CHECKS/compare_proved.py OUT/evaluator claims.jsonl [--plant]
    python3 -B CHECKS/plant.py BUILT_TREE plant.log --jobs 4
    lake env leanchecker --fresh LoomE3
