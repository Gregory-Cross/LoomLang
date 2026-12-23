# Reader A — after reading the five marked programs

Simulated private reader, not human external feedback or independent proof of the marker checker. BEFORE.md remains unchanged. Marked files 0,1,2,3,5 only read after the freeze. Observed hashes:

| Case | Marked SHA-256 |
|---:|---|
|0|095a37f8901d42ab8257cbe90828461308ac2b6d819ea56403cf5bfb1f86af8c|
|1|5fafd0cdcfbc0e879b94e145ac09d88fedde3bd041be27afd8a92723892e408a|
|2|e8a0a38f127eea2e09b5812c9c706049ca96a00098aaf0f2642a6f97728b2ffe|
|3|69b87e758313fa9364e3f19d5be0e7d87b06fbf9638fe02e545b0b6f22114119|
|5|9c1308780467bdbbf60b311ea70e0cfeb5da88838d619a4464a5346b3afd7b28|

The path labels have a useful disambiguation: root/1/0/... vs root/1/1/... mark occurrences in different argument positions, even if the printed child site is identical. The printed begin and scope end comments look like lexical extents; specific after-read/else/outside/parameters-end comments separately mark earlier boundaries. No legend was included in the marked excerpts, so I infer the latter are the structural last-read or release-opportunity labels; I will not claim that they require physical deallocation.

| Case | Target | Marked reading and revised answer | Difference from BEFORE |
|---:|---|---|---|
|0|main.p|Begin at main, scope end return or jump. after-read root/0/0 at x0.|Same last read; add scope-end-on-jump explicitly.|
|0|main.l0|Begin at let l0 after val0; scope end return from body or jump. after-read root/1/0/0 at x1.|Same last read; explicit path/jump.|
|1|main.outer|Begin at outer after a; scope end return from body or jump; after-read root/1/1/0/0 on old, i.e. second operand's inner initializer read.|Same as predicted; path shows which of two old occurrences. First old is not last.|
|1|main.inside|Begin during each inside evaluation after q; scope end return from body or jump. Two after-read markers at use: root/1/0/1 and root/1/1/1, one for each binding occurrence.|Same as predicted; seeing both markers on one line makes distinct binding instances explicit.|
|2|main.outer|Begin after a, scope end return from body or jump. Branch0 after-read root/1/1 at yes. Else root/1/2 and outside root/1 on choose are additional path boundaries, although this actual constant subject will choose branch0.|Before predicted branch/no-read behavior but did not identify explicit else/outside markers. Revised: last-read frontier includes those structural paths, independent of actual constant subject.|
|2|main.choice.b0|Branch binder begins at root/1/1; scope end return from branch or jump. The same comment has both begin root/1/1 and general begin/scope annotation. Since no read, I interpret the path-specific begin as immediately eligible boundary, not an after-read.|Before said no explicit read and guessed a zero-use boundary might exist; now the begin marker makes that convention concrete. Ambiguity remains about whether “begin” means immediate release versus just installation; legend needed.|
|3|test.p|Begin at test definition/call. General scope end return or jump. parameters-end rule/0 at successful rule selection, before v becomes available; that is a structural end distinct from lexical activation end. No explicit local read.|Revision: before only identified matcher and left retention to exit/unknown. Marker provides concrete parameters-end boundary on matched rule, independent of body read.|
|3|test.r0.v|Begin at successful rule match; scope end return or jump; after-read rule/0 at body.|Same; parameters-end label for test.p and begin for v separate source roles.|
|5|main.a_name|Begin after a; return from body or jump scope end; after-read root/1/1/0 on old not arg. Helper call receives prior obtained arg.|Same; explicit structural path.|
|5|helper.x|Begin at helper activation; scope end return or jump; after-read root/0 on x1, not arithmetic return.|Same; explicit path. No new read from passing value into add.|

Assessment of differences: all eight targets with explicit read markers had the correct named read in BEFORE, including the duplicate operand distinction for case1 (seven case-target pairs with one marker each plus case1 inside's two occurrence markers; eight explicit-read targets total). The two other targets had no explicit read; BEFORE correctly noted this but did not supply the marked zero-use/parameters-end boundary as a definite answer. Case2 outer's else/outside frontier was not explicit in BEFORE, so it should count as a partial structural-marker omission even though the actual value always selects yes. BEFORE did not name jump as lexical scope end for any target: the marked notation taught that extra condition. Thus a good named-last-read guess does not imply exact marker agreement.

For a newcomer the notation makes shared child paths and scope-vs-last-read visible, but the most helpful addition would be a one-line legend with an example:
- begin at def/let = when lexical binding enters; scope end return or jump = ordinary scope boundary;
- after-read PATH = after the particular reached read, not after any later consumer of the obtained value;
- else/outside PATH = chosen control edge when the available branch does not read the binder again;
- parameters-end RULE = distinct matched-head transition;
- path-specific begin for unused binder = state explicitly whether it means no future read at installation, release eligibility, or only creation.

Do not infer physical lifetime or total storage cost from these annotations without the evaluation rule. The most informative separating example is case1: one printed use line gets two read boundaries for different inner binding occurrences; a single outer binder ends its structural read frontier only at the second old.

Timing: first marked-file read clock was 2026-12-23T11:10:06Z, after frozen BEFORE clock 11:10:04Z. Completion timestamp in AFTER-TIME.txt. This is tool/model elapsed time, not a human test.
