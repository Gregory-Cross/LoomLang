# 0601 independent novice forecast before run

Read exact `work/PAGE.md` SHA256 5e866d2a98a72d1875fb34a97e6a3e7a65a825fe16345bff04afd819bac4f7e0 and accompanying network/cycle JSON only for format; no author proof/results. Own 4-vertex directed network in reader-work/own-network.json, own hand witness reader-work/own-certificate.json, freeze before finder/run. Includes parallel edge positions, incoming source, outgoing sink, selfloop to separate net balance from gross. Source0,sink3; ordered edges from page schema and own flows:

|edge|cap|flow|
|---|---:|---:|
|0→1 (first)|2|2|
|0→1 (second)|3|3|
|1→0|1|1|
|1→2|3|3|
|1→3|1|1|
|2→3|4|4|
|3→2|1|1|
|2→2|7|7|

All cap bounds true. Source out5−in1=4. Interior1 in5,out1+3+1=5. Interior2 in3+1+7=11,out4+7=11. Sink in1+4=5, out1, net4. Cut bitmask3={0,1}, includes source, excludes sink, within 4 bits; only outgoing crossing edges 1→2 cap3 and 1→3 cap1, total4. For every feasible flow on this graph net source = sum across cut outward flows minus inward flows (interior cancels; loops and internal edges cancel); outward flow ≤ capacity4 and inward nonnegative. Thus submitted balanced flow achieves maximum4. Predict exact honest certificate returns natural1 if adequate logical allowance and no host stop. Untrusted finder may choose different no-circulation witness, still max4 and cut maybe same or another equal-capacity; no requirement it reproduces my circulation. Changing cut1={0} makes cap5≠value4, reject even though same submitted flow maximum. Changing first flow2→3 exceeds cap and balance, reject. Tests distinguish parallel edges by written positions and gross vs net source5 not max. An actual returned1 means **this submitted network's exact written flow** obeys capacities and net balance, and no feasible flow on same network larger. Returned0 failed certificate only, not a proof flow is not optimal (bad cut control), not “no feasible max flow.” Cut/interruption/host refusal/wrong-kind not mathematical answer. No proof of all inputs or finder completeness from one run.

Await exact bound evaluator. No actual run yet.

## First bounded execution attempt

Exact page finder generated no-circulation alternate solution `[4,0,3,[[0,1,2,2],[0,1,3,2],[1,0,1,0],[1,2,3,3],[1,3,1,1],[2,3,4,3],[3,2,1,0],[2,2,7,0]],3,4]`, hash2b1b3dbbba97d2785242e9e1e4b85ec417f339edf6ffa5b8d20539b8f64d67f2, independently both source/sink net4, interior balanced and cut cap4. Both own and finder converted starts accepted tool generation (file hashes8d99e7dec6c90c528b1e1c93d1e28536b9d83132ee7c47ea9d132b9d9f119629 and b101815ac4c94ae5905dc0d9491e131a8541246b5d46890adffb23580fa9c304). Badcut control only mask3→1, certificate hash2c29b9762658fa966103c07a4325fcd1092ad48a7e3415b7f1bedb4f174c9cc7, converted start016ebbd4a921e43de9cd296f05589d9c7d73a32e46fe5f284dea35e20b34d6f7. Lead authorized exact bound E4 runner `measure.run(doc,expected)`, ordinary, child4GiB/60s/512MiB stream/1MiB line cap and shared slot wait180s. First hand case attempted, shared lock wait reached180s before evaluator launch; no run output, finder/badcut NOT RUN in batch. **PARTIAL page learner: both mathematical certificates found/converted; actual evaluator panel not yet launched.** Not evidence of wrong result or bad certificate; retry only on natural slot availability, no bypass. No raw records saved.

## R1 second deferral and R2 reconversion (next attempt)

A second R1 attempt also reached 180s global lock wait before any evaluator launch. Lead then provided repaired R2 `program.json` SHA256 250f0f44afaeab17f2a07e0a87021a3e9b7a3152a5fe1285445b874cae0c67cf (R2 manifest matched); R1 graph retained separately, no compiler answers inspected. Reconverted exact same three own certs in fresh reader-r2-work, no changed values: own-start SHA256 c4e680a62c20311de7635d70be3c0ae7c5de9b98d6fba67238bea2d389485e6a, finder-start f22c88ee1188cb38dba0bb3313fa1daecb4bbf472762c766496540b0ddd1a402, badcut-start 31fa4d057a007076527979e37f85ff371b80b7f25d0445c8c356da51bdb2882f. Exact predictions unchanged. R2 first attempt also reached shared-lock wait180s before launching any child. All three R2 actual evaluator offers remain NOT RUN at this point; three bounded queue waits across revisions, no failed checker result. No bypass or raw records. Author informed full R2 theorem checked elsewhere; this independent actual novice panel still pending slot.

## R2 actual retry, final result (after deferrals above)

The updated runner acquired the same shared lock using blocking flock with a bounded 180-second alarm, without bypass. All three previously frozen documents now completed as expected. The runner serializes each parsed start itself, so the following submitted-byte hashes differ from the pretty-printed frozen document-file hashes; the semantic documents are unchanged.

| Case | Result | Paid W/C | Lines | Bytes | Record SHA-256 |
|---|---:|---:|---:|---:|---|
| own, circulation + selfloop | 1 | 20332/1334 | 4917 | 12784050 | ef46be29724049518e8bc2d09466ec8e0612bceee1234f2cc26710f34ad7ba56 |
| finder, no circulation | 1 | 20146/1298 | 4917 | 12786508 | ed3b3f662098fc183019626d85337fb4d550bb4646a3c9d44d949a27065754aa |
| badcut, only mask changed | 0 | 19897/1307 | 4851 | 12600498 | 380b357aaf8100cbcbeea6ddae0500533b3ca23d7e436bff38c238bba36cb39b |

All exit 0, stderr empty, complete, matched; 0.4114/0.4055/0.4234s and peak RSS 8144/8316/8352 KiB respectively. Submitted-byte SHA-256 respectively 3ed95468abb8472b7d9e9ec5e7888afd9b6961ca7909b6c4ab0c2daadb607466, fc99899d744496b91fee944cacb4fcb4da40ad75c30759a96b1f2a1788d211c6, 62a0c2a19a96e27b7eefecdcbc457c0730f7380337a36df01cc6ca99afcce34c. No raw records retained by this reader. Final independent novice PASS 3/3 for the R2 candidate only; prior R1 and aborted wait attempts remain NOT RUN, not disagreements. This is finite Linux evidence, not an installation claim or independent proof verification.
