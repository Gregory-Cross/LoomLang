# Independent beginner reading — PAGE.md only

**Verdict: PASS WITH NITS.** I could tell what the main mathematical claim is and what it does not establish, without seeing any other Loom or Lean material. This is a reading verdict, not a verification of the claimed Lean run or source binding.

## What I understand the proof to mean

The proof is about exactly the written `main(x) = x + 2` program, not all programs that happen to have the name `main`. If a run represented by the formal rules returns an answer, a natural-number input returns the input plus two. For a tuple or case input, the answer is the distinguished empty option value. That option value is itself an answer; a refusal or interruption without a return is different. The claim does not promise that every run returns, since running out of an allowance or being interrupted can stop a run.

The first theorem describes what the logical evaluator's answer is. It splits the input into its possible forms and checks the claimed answer. The second theorem connects a run that actually returns to that same answer. I understand the additional sentence about `whole` as a report of a further theorem about cost and sufficient allowance, not as something the two printed snippets establish by themselves. I cannot independently check the proof or the named axioms from this page alone.

## If the program changes

If `+ 2` is replaced by `+ 3`, the old statement is false even at input zero: it predicts 2, but the changed program returns 3 if it completes. The proof must be tied to the actual program graph and the statement must change. A proof checker accepting some other, weaker statement would not establish the original claim. This is not a certificate that a compiled executable, installation or physical runtime behaves correctly.

## Beginner nits / terms needing explanation

1. **Resolved graph, shelf, site sum, left local, right literal:** an explanation in everyday words would help (the exact stored program structure identifies the input reference and constant). I couldn't tell what `0` in `program.value 0 [x]` refers to, or why `[x]` is in brackets. These matter to a reader who wants to trace the statement, even though the main idea is understandable.
2. **Lean and kernel:** say briefly that Lean checks mathematical statements and their proofs, and the kernel is the trusted proof-checking part. Explain that the listed axioms are assumed foundations, not facts proved by the page. I wouldn't be able to interpret their individual names.
3. **Proof notation:** `theorem`, `:`, `→`, `:=`, `by`, `rw`, `cases`, `rfl`, `h`, `hr`, `some`, and the chained `.symm.trans` can look like a different programming language. Many are already paraphrased, but `rw` could be explicitly glossed as rewrite and `h`/`hr` as the assumptions that this is a valid run and that it returned. `Option.some.inj` means equal wrapped values have equal contents.
4. **`whole`, tariff, work, construction, exact paired cost:** explain that the two allowances are separate counts for reference work and construction, not elapsed time/memory, and name or show the `whole` theorem's actual statement if the cost/completion assertion is part of the teaching goal. As written I can follow the illustrative number but not derive it or identify precisely which theorem guarantees the general cost. The `wrong-kind quote is paid instead` might be read as unconditional; say it is paid only if the relevant grant permits it.
5. **Input scope:** `whatever the input` could be read as arbitrary external bytes or text. Say `every input Value admitted to the model` or similar. The following paragraph does explain the three input forms, so this is a clarity nit, not a contradictory claim.

The natural-input example and the changed-constant counterexample are particularly effective. Keep both. The distinction between a returned empty option and no returned answer is essential and should also stay.
