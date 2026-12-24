# The proofs of B (sorting networks), read and rebuilt

**The proofs hold and say what they should. No theorem gives a price. B's own checks notice none of the five changes; `Pins.lean` notices all five.**

## Build

- Lean 4.34.0, one thread, from no compiled file: **25 modules** (13 of the base tree and the two shelf files, B's 11 and its printer; `Read596` counted with B's), every exit code 0, 89 warnings (outdated names, unused arguments), 54 seconds. Module by module in `build.log`.
- Tree: `e4/reference/lean`; the nine patches that B names, from `cloud-deliveries/2026-12-24-three-proofs-read`, commit `14fbffcb8b2a0f2f5f654f6569db35ecc33986f6`, branch `claude/cloud-2026-12-24-three-proofs-read`; `Shelf4/Meaning` and `Reading` made from them as in `stage-proof.py`; B's files, `Read596.lean` being its own copy from its delivery 0596. All 30 sources in B's `CACHE-MATCH.tsv` are byte for byte the ones I built or staged.
- Axioms of every printed theorem: only `propext`, `Classical.choice`, `Quot.sound`. No `sorry`, `native_decide`, `ofReduceBool` or `axiom` in B's files.
- B's 124 delivered files match their listed digests.

## The theorems

Full text in `STATEMENTS.md`.

- **Any run** that returned yes or no had a valid question; yes: the network sorts every list of n naturals; no j: it doesn't sort input j. Any input, allowance, interruption and n.
- **Every valid network** has a price from which on it gets the right one of the two answers. So a sorting network always gets its yes with enough allowance. B leaves that step to the reader; `Pins.lean` proves it (`yes_iff`, `no_iff`).
- Valid means i < j < n for each comparator. A pair written the other way gets no answer.
- **Not proved**: any price or allowance in n (by hand in B, I did not check it); what a wrong input returns. B says both openly.

## The program is the delivered one

- B's two readers, run again: `measurement/program.json` and the Lean program give the same 9,395 bytes. Its generator, run again on the JSON, gives `NetProgram.lean` byte for byte.
- My own way (`tools/Decoded.lean`): the JSON, read by the base tree's Lean reader `LoomE4.Decode`, is the program of the theorems, in full print of 50,221 characters. A copy with one `and` changed to `or` is told apart. The JSON text itself isn't printed from Lean: labels and layout of the file have no place in a Lean program.
- The model run on that program: 4 wires yes at 12,110/1,050, first comparator left out no at 12,348/1,099 with j = 1, the two prices B measured on the evaluator; n = 0 and 1 yes; 2 wires without comparator no; five wrong inputs `truth.0`; allowance 1,000 cut. `prog/decoded.txt`.

## Five changes, all proofs still building

Differences in `plant/P1.diff` to `P5.diff`. B's own checks: all modules build, only the three axioms, the two program printouts agree. B has no list of statements and no Lean examples. Its fault runs change the program, not the proofs; NOT RUN here.

| Change | B's own checks | `Pins.lean` |
|---|---|---|
| P1 `SortedN` is never true: a no says nothing | silent | noticed |
| P2 `valid` is "the program's check returned 1" | silent | noticed |
| P3 `binary` is always true: the zero-one theorem says nothing | silent | noticed |
| P4 the run theorem speaks only of allowance 0, so of no returning run (`tools/Zero.lean` proves that) | silent | noticed |
| P5 a yes speaks only of inputs that are sorted already | silent | noticed |
| P6, one more: `typed_returns` promises some answer, right or wrong | silent | noticed |

In P1, P2 and P3 the old definition stays under a new name (`SortedN0`, `valid0`, `binary0`) for the inner proofs. Unchanged files: both silent (P0). Output in `planted.md`.

## Doubtful or worth knowing

- `Pins.lean` guards the words, not the program: its text is guarded only by the comparison with the JSON, which nobody runs in the Lean build. PROPOSED: whoever joins these proofs takes both.
- "Every input" means lists of natural numbers.
- The base tree's own check of its folder: NOT RUN.

Tools: `stage.sh`, `inputs.py`, `build.py`, `docs.py`, `Decoded.lean`, `Zero.lean`, `plant.py`, `statements.py`.
