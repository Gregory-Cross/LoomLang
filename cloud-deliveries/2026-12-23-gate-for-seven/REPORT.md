# The comparer and the gate learn the seven operations

| What | Verdict |
|---|---|
| **The comparer has a fault on main today**, for edition 3 | A run that a schedule stops after a commit is called malformed, and a wrong line after that stop then counts as "incomplete", not as a mismatch. **Smallest start:** one read of the parameter, stopped after its commit (`Report02` of the edition with the schedule `["d","n0",1]`, `commit`). It is kept as "after a commit" in `stream_compare_test.json`. Repaired by patch 5, which also applies to main alone |
| `1-bitwise.patch` of the review, the two lines set by hand | **PASS**. The rest of that patch has a fault that I found in the rehearsal: `choice_shapes.py`, run by itself, stops at its import. Patch 4 of mine repairs it |
| `4-kept-test.patch` | **PASS WITH NITS**: `counts` expects one block too many if a program divides and its pool writes zero in binary. None of the 87 kept starts has that. Repaired by patch 8 |
| Comparer for a4-pair | Done. 87 + 580 + 2,000 starts: no right record is refused any more |
| Gate for a4-pair | Done. It withholds every run until the table of stored starts is there |
| `plan_runs.py` for a4-pair | Done |
| One tree | Every patch applies by the commands of [INSTALL.md](INSTALL.md), and the Linux tests end as on main |

**Still open**
- **Owner: planned stops, rules and shared operands.** The gate on main withholds every start of edition 3 with one of these, on purpose, although images can run them. I kept that, so a4-pair is treated alike. Of the 87 kept starts 32 are withheld for it, and each such row would be a failed run. `optional-three-forms.patch` opens all three. I recommend it before the edition is measured.
- **Owner: programs that only report.** I read "the first gated launch allows Match only" to mean that such a program of a4-pair is withheld too, unlike in edition 3. One line, `ONLY_MATCH` in `p2_gate.py`, decides it.
- **Owner, from before:** the price of `and`, `or`, `xor` (R+1), the line for a division that finds no room, and the 561 new rows of the source gate's open item.
- **The table of stored starts of a4-pair.** I named it `E4-A4`, PROPOSED.
- **Another reader** for my own lines (part 7).
- **Windows:** nothing here ran there.

Statements are INFERENCE from my own runs unless marked. The corrections are PROPOSED.

## 1. The lines that only the reviewer had read

- **The lines with `LATER`** in `start` of `a1_emit.py`: there are three. I put each back to edition 3 alone, and `a4_compared.py` failed each time (87, 87 and 27 starts no longer taken). For the older editions they decide as before.
- **The kept test** passes: 87 starts, 348 runs, 12 faults seen. I held `formations` and `counts` against 580 other starts and four with zero in binary. The only difference is the nit above.
- **The comments** change no token, and what they say fits the code that I read.

## 2. The comparer

It checks that both outputs are equal byte for byte, that the lines stand in an order that a run can have, and that formed values are numbered without a gap. Only a result can be agreement, and only a difference after the reference's own exit 0 is a mismatch.

| Rule that was false | Since | Effect before |
|---|---|---|
| an event has a commit or a stop, never both | edition 3 | every stop after a commit: 2,160 of 2,160 records |
| every ruled call finds a rule | edition 3 | 28 records of the edition's own starts. No image can run such a program yet |
| an event comes before anything else | editions 2 and 3 | 154 right reports before entry. This is a wrong word, no wrong verdict |
| only a3b-pair has analyses | a4-pair | every record with an analysis |
| a paid formation gives one name | a4-pair | every division by a positive number |

**Edition 3 with an analysis is right on main.** That fault, which the last review named, is one of a4-pair only.

**The new rules.** A stop after a commit must be the one that the start's schedule orders. A failed call ends the run and is no result. A division pays 3 for its pair and one for each digit of its two numbers; with 3 it must give one name, with more it must give three, in the order quotient, remainder, pair, with that many digits and these slots.

**As strict as before:** about 21,000 streams of older profiles with planted changes, in streams that main took. Where main refused, the repaired comparer refused with the same words, without exception ([as-strict-as-before.txt](results/as-strict-as-before.txt)).

| Starts | Runs | Now | Before |
|---|---:|---|---|
| 87 kept | 174 | all equal | 36 called malformed |
| 580 of the evaluator's session | 1,160 | 1,156 equal; 4 meet the limits of both programs and stay incomplete | 90 called malformed |
| 2,000 of dot/0429 | 4,000 | 3,972 equal; 28 are refused documents without a record | 588 called malformed |

## 3. The gate

[PLACES.md](PLACES.md) lists every place. The gate nowhere assumes that an operation forms one value.
- **2,667 starts and 634 exchanged from edition 3**, with the compiler's own record: every answer of the gate fits the evaluator's. Nothing was released that the evaluator refuses ([gate-on-many-starts.txt](results/gate-on-many-starts.txt)).
- **Without the table** each run is withheld with "there is no table of stored starts E4-A4 in this tree", also a refusal or a planted image, which go around the gate in other editions. A row that isn't in the table, or differs from it, is withheld too.
- **The rules in force** hold: a withheld run counts as failed; a difference after another exit than 0 of the reference is incomplete.
- Two older tests used "a4-pair" as an example of an unknown name. They now say "a5-pair".

## 4. The planner of runs

A subagent wrote it; I read it and tested its prices with my own operands. It needed the seven prices, their values, programs that use them, and an outside source: 79 prices and 60 endings read from the evaluator.
- All counts of the older profiles are unchanged. a4-pair adds 7,560 random runs.
- Prices against the evaluator: 6,042 runs of mine and 29,466 of the author, 0 different.
- The author planted 19 faults, all seen. A wrong price is seen only by the stored numbers, since both sides of the test ask one function.

## 5. Tests

- **New:** `stream_compare_test.py` (12 kept records, 34 faults in records, whole comparisons with a stand-in for the launcher) and `p2_e4_test.py` (13 tests).
- **38 faults planted in the repaired code, 38 seen** ([planted-faults.txt](results/planted-faults.txt)). On main without the repair the new comparer test fails.
- The existing tests of comparer and gate pass.

## 6. One tree

I ran the commands of INSTALL.md from the page itself in a fresh clone. Main had moved to 67de2b18, in the design and the Lean text only. Three tests end early on Linux, with and without the patches: `a1_rules.py` and `a1_jumps.py` need the pinned assembler, `test_a1_import.py` a Windows module. I ran the comparer's cases inside `a1_rules.py` apart: right.

## 7. My lines that need another reader, the most dangerous first

1. `stream_compare.py`, `scheduled` and the test beside it: too wide, and a run that stops wrongly passes as in order.
2. `stream_compare.py`, `divided`: the only rule that finds a wrong numbering that both programs share.
3. `p2_runs.py`, `untabled`, and its two calls in `order` and `ask`: they keep a run without a table from being released.
4. `p2_gate.py`, `ONLY_MATCH`, and its test in `_purchase`.
5. `p2_resolve.py`, `PRIMS`, and the tests with `LATER` in `p2_verify.py`: both decide what a right record is.
6. `stream_compare.py`, the parts for a failed call and for a report, and `result`: they must never become agreement.
7. `p2_receive_e3.py`, `BINARY`.
8. `plan_runs.py`: `price`, and `pay` where it forms a paid shift.
9. `choices.py`: two constants moved above the imports.
10. `optional-three-forms.patch`, if it is wanted.

## NOT RUN

- Windows: the launcher, `gate_trial.py`, `stream_compare.py` as a program, `check_pins.py`, the source gate, `a1_offer.py`.
- A real stop of an image at its memory guard. As asked, I planted no memory fault. The comparer's own form of such a stop equals the evaluator's planned stop for 13 events of five of the seven operations (none of `and` or `or`), but for the cause.
- The other price of `and`, `or`, `xor`.

Lessons: run each test also by itself, as its page says; a wrapper that loads modules first hid a broken import from a review (`choice_shapes.py`, patch 4).
New ideas: (1) let the installer's page be run by a script, block by block, in a fresh clone (`checks/rehearse.py`, tools); (2) feed the evaluator's record to both sides of the comparer for every stored start after each new edition: it found three false rules in a minute (`checks/editions.py`, tests); (3) keep the names of editions, profiles and tables in one place that the gate and the tests read, since several files now need the same new line (compiler).
