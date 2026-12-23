# Simulated reader B — after marked versions

After freezing BEFORE.md, read only the five marked .loom files. The following uses their exact marker paths, distinguishing lexical scope end from predicted structural last-read/release candidates. "Jump" is an added scope-exit alternative stated by the marking but not exercised by these displayed programs.

| Case | Target | Begin and scope end after seeing marks | Last-read (or alternative marker) |
|---|---|---|---|
| 0 | main.p | definition entry; return or jump | after-read root/0/0 (x0) |
| 0 | main.l0 | let obtains val0; scope ends return from body or jump | after-read root/1/0/0 (x1) |
| 1 | main.outer | let obtains a; scope ends return from body or jump | after-read root/1/1/0/0 (old in second inside child) |
| 1 | main.inside | begin at let in each inside evaluation; ends return from body or jump | after-read root/1/0/1 AND root/1/1/1 (one use in each child occurrence) |
| 2 | main.outer | begin at outer's let; scope ends return from body or jump | branch 0 after-read root/1/1 (yes); else marker root/1/2; outside marker root/1 (alternative with no yes read) |
| 2 | main.choice.b0 | begin root/1/1, branch 0; scope ends return from branch or jump | no after-read; binding unused |
| 3 | test.p | begin definition/call parameter slot; marked generic scope end return or jump; parameters-end rule/0 at pattern rule selection | no local read; ends parameter-specific availability at rule/0 |
| 3 | test.r0.v | begin after matching rule 0; scope ends return or jump | after-read rule/0 (body) |
| 5 | main.a_name | begin at let; scope ends return from body or jump | after-read root/1/1/0 (old) |
| 5 | helper.x | begin definition entry; scope ends return or jump | after-read root/0 (x1) |

What changed: the markings resolved the name test.p as both a beginning parameter slot and a parameters-end point at rule selection (my frozen answer flagged the ambiguity but omitted the exact boundary). They make explicit two mutually exclusive no-read alternatives for outer in case 2; the frozen answer mentioned else only, not the "outside" alternative. They add explicit structural paths and jump exits; frozen answers correctly found the same written last-read sites, including repeated inside occurrence, and only mapped the program's return exits. The outside marker label itself is opaque: I can locate root/1 as choice and contrast it with root/1/2 as else, but absent a legend cannot confidently explain *which* outside condition triggers it (nonmatching subject seems plausible, not established by this material). In case 3 generic scope-end text and parameters-end on rule line should be explained as distinct if that's intended; the latter visibly removes parameter availability before body read.

After-read marker doesn't cancel already-obtained operand: in case 1 first result is held through second evaluation until twice; each occurrence ends its own inner binding. In case 0 each read's obtained value stays available for the enclosing add despite structural last-read. Case 5 helper's argument value is already obtained from main's arg, but main's later old read is a separate occurrence with same main binding; helper.x is another binding, last read x1, held through add. Neither a lexical scope end nor a structural last read proves physical data can immediately vanish.

Verdict as simulated reader: marked versions are clearer for duplicate child occurrences and conditional branches, but the semantics of "outside", parameter-specific end versus generic scope end, and "jump" need a compact legend. No underlying implementation validation performed.
