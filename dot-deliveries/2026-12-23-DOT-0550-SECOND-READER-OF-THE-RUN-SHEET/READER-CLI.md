# Independent page CLI controls: PASS

Following the page commands only, no tool source inspected. Bound RUN-SHEET.md SHA eb1169eb820201ed8ebf726ed198a00357053c2d7afb0f37016faa9859883426, exact cloud run_sheet.py SHA 0dbf705f3c5b1581bea11d0732a1445a2989b3ffafcff656f8c04295ca4059d0, first.json SHA 2f9da94d544114c28b50fb0db227eb2b7755c497344508ea1038165154f7804b. Ran with existing lead-built local q0550/build/evaluator binary SHA eea5f67072f0fefebd120d7839e8237c3714d56078f7d3474d95b33f7adcc840. No claim of independent build provenance. Each call under one shared flock, 4GiB VM cap, 90s external timeout. Three newly created scratch folders, no raw records copied into report.

| Sheet | run | local check | same program repeat | sheet SHA |
|---|---|---|---|---|
| ordinary first.json | finished result7 exit0 | files named match exit0 | same program, same bytes exit0 | 8fbc11faca8d61470d1e9bfd84d1794c82829dcac43058a7d02d1b5b75898a99 |
| linked-exact first.json | finished result7, debit[33,3], available[4,2] exit0 | files named match exit0 | same program, same bytes exit0 | 19e69c7d17f755c8de10556b03d6beff1c23fef06882883d8b860db5c362c22b |
| modified start (W=0, label reader-cut-zero-work) | finished stop axis work exit0 | files named match exit0 | same program, same bytes exit0 | 8765ce7ac0f243bd41811d09ebcdaf64ed693ffcb8b3f0ef4f648d36048e7439 |

All 9 CLI calls completed as predicted. Cut case demonstrates “finished” includes a semantic work refusal, not a successful returned value or document refusal. Actual result/projection excerpts and sheet digests in reader-cli/CLI.log. Modified short-start.json is a local scratch recipe changing only W and start label. Exact record bytes private to scratch run folders (do not publish them). No broader checker semantics or compiled conformance claim.

Commands per case (absolute paths in actual invocation): python -B <tool> run <start> <new folder> <evaluator> [linked-exact]; python -B <tool> check <folder>; python -B <tool> check <folder> <evaluator>. Same start/evaluator and observer inside sheet used for repeat; no guessing from tool source. 
