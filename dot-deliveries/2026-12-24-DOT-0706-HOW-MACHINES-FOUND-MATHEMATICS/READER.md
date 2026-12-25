# Independent count and classification reader

**PASS WITH NITS.** The counts reproduce exactly from the supplied 20 rows. The classification is a reasonable descriptive coding, not a uniquely supported allocation of causes or a causal estimate. I read only CASES.tsv and COUNTS.json, whose SHA-256 matched the two frozen digests, respectively 052c81ec4c01f42ce3a42317c545c80093fdb00cce5ede31e0d69c8aa83c62ed and 5cc66ec5ae0cace1ad52bd8c59da034e0502dc99dabfa971100a6481f83b5b57. No report, scripts, or external sources inspected.

## Mechanical counts

I independently parsed TSV rows with Python's csv.DictReader, split the Contributors and Principal fields on whitespace, and compared the ordered list of matching IDs to each JSON list. There are exactly twenty unique sequential IDs 01–20, one principal per row, and every principal is among that row's contributors. All twelve ID lists and the special-language list match.

| Tag | Nonexclusive | Principal |
|---|---:|---:|
| R | 18 | 12 |
| S | 10 | 2 |
| H | 20 | 4 |
| C | 5 | 2 |
| V | 13 | 0 |
| L | 1 | 0 |

Principal totals 20; nonexclusive totals 67 tag assignments (not 67 separate discoveries). Literal non-"No" values in Special language give five: 01, 05, 07, 08, 11. This is exactly the reported list, but see the phase/type distinction below.

## Whether the principal tags follow

The two frozen inputs do not supply a tag legend or tie-break rule. Interpreting R as representation, S as search, H as human insight, C as computational scale, V as verification, and leaving the one L undefined, the row text supports many of the labels. It cannot identify the one dominant cause from the descriptions alone, especially where detailed original procedures or labour are explicitly unknown. Examples:

* 01 (H rather than R): discharging and a finite unavoidable catalogue jointly make the problem tractable; the representation and the mathematical reduction are entwined. A later Coq check does not establish the original principal.
* 04 (R rather than algorithm/search): lattice representation and LLL both changed tractability; the row's “better method rather than new hardware” separates it from C, not necessarily S. S is absent despite an algorithmic search, which may be warranted by a narrower S definition.
* 07 and 11 lack R despite explicit equation/negated-goal and Boolean/clause encodings. If R requires a new mathematical representation rather than a routine encoding, that distinction should be explicit. Their principals S and C are plausible; neither choice follows deductively.
* 05, 08, 10 (R): specialized constraint/graph representations are salient, but symmetry reduction, search heuristics and/or extensive computation were also indispensable in the described pipelines. 10's 7.1 million core-hours plausibly supports C/S as an alternative principal; time does not itself establish dominance.
* 13 (C): large distributed resource use supports C, but the congruence/divisor parameter reduction may have been what made that resource use productive. A counterfactual using the previous representation/algorithm is absent. R or S are defensible alternate principals.
* 15, 16, 18 (H): mathematical interpretation and exact proof plausibly matter, but attribution, structured matrix iteration or metatile substitution remain representation/search contributions. The single L tag on 16 cannot be evaluated without its definition; the row contains a low reported numerical convergence fraction, not by itself evidence of luck as a principal cause.
* 17 (R): the finite rank-one move encoding and basis structure are important, but reinforcement learning and training may justify S. Training total is unknown.
* 03 and 19 (R): both rows explicitly say detailed original search was not reached; a representation is established or reconstructed from context, but its principal causal role is contingent, especially for 19's newer rank32 instance where exact search steps are absent.

Thus the count correctly characterizes the author's coding, not a finding that twelve discoveries were caused primarily by representation in a controlled comparison. A simple sensitivity illustration, **not a corrected count**: choosing S rather than R for 04, C rather than R for 10, R rather than C for 13, and S rather than R for 17 would yield R=10, S=4, H=4, C=2. This demonstrates the effect of a few plausible choices without invalidating the original descriptions. A declared coding rubric and blind second rater would make interpretation stronger.

## Special language: split the five

The exact five non-No cells do not establish that five discoveries depended on special programming languages. According to those cells, 01 (Coq), 05 (Boolean constraint/proof language) and 08 (HOL/Isabelle) are later verification/checking phases. 07 (EQP/Otter) and 11 (CNF+DRAT) concern original search/check. Further distinguish an equational search language, a constraint input format, a proof certificate format, and a proof assistant language. In particular, CNF and DRAT are described by the row as formats, not necessarily a new general programming language. A conservative phase count is three explicitly later, two explicitly original-search/check; under a narrow notion of “special search programming language,” 07 is the strongest original case and 11 is a separate format case. Even 07's row does not prove its language was indispensable rather than the prover's algorithm.

Most remaining cells say “No demonstrated DSL” or mention unknown software. That is absence of demonstrated evidence, not proof that no specialized language was used; CAS scripting and exact domain libraries further blur the boundary (e.g. 06, 09 and 03's later GAP/Magma). No time comparison or historical causal claim can be independently inferred from the count alone.

The exact list and numeric totals therefore merit PASS; causal and special-language interpretations merit the qualifications above. I did not verify any historical source, publication date, runtime figure, discovery priority, or identity outside the two frozen inputs.
