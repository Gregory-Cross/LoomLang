# Independent final 0549 retest — original panel PASS, new narrow local RETURN

SOURCE final checker q0549/stage/compiler/m2/machine/check_image.py SHA256 945e1b8ab3d15f3665430558d61bb7b8e8ce055ca28546b36e611cfa02d25c7f confirmed before any retest. No lead result summaries or proof inspected. The independent original 14-control script was copied with ONLY checked file path and expected source hash changed (reader-retest-final.py SHA 3710e72854cfefd28657f5ede844c8be295fd873d8346ee86ee41fa29c71668c). Exact original decoded body digests remain identical. AST-extracted checker functions, local bool/equality require/agree, Python -B under 1 GiB virtual memory and 10 s timeout, exit0. No full PE gate, actual assembly generation or native execution in these synthetic tests.

| Original control | Final isolated decision |
|---|---|
| D0 healthy | ACCEPT |
| D+ inverted Boolean | ACCEPT |
| D+ forward diamond | ACCEPT |
| D1 skip first carry | REFUSE return without initialized driver arguments |
| D2 lost override true | REFUSE answer at the end |
| D3 member refusal spin | REFUSE way of silent return may repeat |
| D4 wrong site | REFUSE way of a driver |
| M0 healthy | ACCEPT |
| M+ opposite equivalent branch | ACCEPT |
| M1 tail refusal transfers | REFUSE call after failed handover |
| M2 paid transfer bypass returns | REFUSE return before paid handover |
| M3 prior release refusal transfers | REFUSE call after failed handover |
| M4 wrong release order | REFUSE order of the releases before a jump |
| M5 successful hand then silent spin | REFUSE way of silent return may repeat |

All 5 positive and 9 negative original controls now correct; 7 prior local false accepts closed. SOURCE checker now carries initialized flag, uses per-path paid hand/release success/refusal edges, requires completed pending transfer at return, enforces explicit answer along silent return and rejects cycles there. This is a real local improvement, not a native theorem. ABI addresses/room/argument values/origin, cleanup ranking, physical ownership and self-tail paths are outside this specific independent panel.

## Fresh narrow residual from source inspection
A zero-handed field must mean successful group completion, not merely “either answer allowed.” Final checked_driver only calls silent_end on **fallthrough** when word=="jne" and compared[0]==0. Its ordinary RETURNS condition checks initialized and met[0]==0 but not the value returned. Equivalent branch orientation `cmpq $0,16(%rbx); je Ldone` can take the zero branch, after which `movl $0,%eax; ret` is accepted. The otherwise identical correct `movl $1,%eax; ret` is also accepted. Compare address illustrative, not ABI proof. Fresh separate pair frozen before run (reader-retest-extra-freeze.md, sha256, script/log); exact body digests 70fd63c969bbc4551bf49052d27efa06648c3fc5662999bd9c8ce6112d652c57 healthy ACCEPT and 750e4c30fca8e08fae29a62cfdf9b3aeea300a2222d2a6d16bae9ccafbe7ee8c corrupt ACCEPT. This is a local synthetic control counterexample; no full-gate or reachable native failure asserted. Fix require silent_end on the matched zero path for **both** orientations (and reject any alternate path to return lacking its checked answer); preserve healthy taken branch. Original panel independently passes; expanded local verdict RETURN narrowly on this new result.
