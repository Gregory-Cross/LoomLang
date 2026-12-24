# Visitor D results

10/10 tasks correct on initial first input; 20/20 total supplied inputs, with no source revisions. Every run complete, exit zero, empty diagnostic, stop null and public-projection result. Source SHA freeze reverified. The programs for the two inputs for each task are byte-identical when serialized as the program member.

|Task|Results|Paid W/C for each input|Program tries|
|---|---|---|---|
|T01|11, 13|[95, 7], [92, 5]|1|
|T02|26, 18|[182, 13], [184, 11]|1|
|T03|4, 0|[200, 14], [32, 2]|1|
|T04|6, 0|[88, 8], [53, 2]|1|
|T05|option.0(⟨⟩), option.1(8)|[31, 4], [71, 8]|1|
|T06|3, 0|[763, 46], [35, 3]|1|
|T07|4, 0|[712, 47], [31, 2]|1|
|T08|6, 0|[433, 30], [39, 2]|1|
|T09|1, 0|[871, 60], [119, 8]|1|
|T10|1, 0|[238, 15], [79, 4]|1|

## Documentation friction
The visitor-sheet and words page are sufficient to encode these tasks. A single small example of E4 nested composition, e.g. taking a field of divmod inside a tail call or directly composing shr with and, would remove the remaining uncertainty about whether E4 operations obey the same compositional restrictions as E3. The E4 page identifies get positions explicitly, avoiding the common need to infer a tuple projection. WRITE gives precise case_of restriction and LONG-LOOPS demonstrates allowed placement as a call argument; these were the highest-value syntax sentences. The E4 reference rules/descriptor were not needed beyond WORDS for these tasks. A mechanical script reduced JSON transcription work, but all ASTs and expected outputs were independently authored from the restricted pages, so this does not measure novice typing burden. No adaptations after execution.

Scope: observed 20 supplied inputs only, not universal evaluator qualification or proof of the programs. No front-page navigation or playground test.
