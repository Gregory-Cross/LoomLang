# Independent Linux developer tutorial reader — PASS WITH NITS

Read PAGE, compile-linux.py, frozen source bindings/profile, and the two transport shim headers, before running. Verified SCRIPT-FREEZE and FREEZE hashes against the supplied files. Read the bound recursive-sum and simple addition templates and catalogue only to understand the input grammar; did not read author captures, prior result reports, shelf answers or card's test observations. The wrapper verified its listed source preimages and assembled postimages, applied the eight scoped patches, and built the regular evaluator projection and native C in my own fresh empty /tmp workspace. No installs. Python 3.12.16, GCC 14.2.0, official workshop OCaml 4.14.1. Shared absolute build lock used for both calls. Wrapper defaults profile=a4-pair, seconds=60, max_bytes=2GiB; requested both observers.

## Commands (paths represent the explicitly supplied artifacts)

```
python -B DELIVERY/compile-linux.py --inputs INPUTS --work OWN_EMPTY_WORK --lock ABSOLUTE_SHARED_BUILD_LOCK --ocamlopt ABSOLUTE_WORKSHOP_PREFIX/bin/ocamlopt --program INPUTS/examples/03-recursive-sum/program.json --kind value --input INPUTS/examples/03-recursive-sum/input-2.json --compare --observer both
python -B DELIVERY/compile-linux.py --inputs INPUTS --work OWN_EMPTY_WORK --lock ABSOLUTE_SHARED_BUILD_LOCK --ocamlopt ABSOLUTE_WORKSHOP_PREFIX/bin/ocamlopt --program OWN_PROGRAM --kind value --input OWN_INPUT --compare --observer both
```

All substituted paths were absolute in the actual calls. Second call reused the unchanged wrapper's cache. Own program/input and PREDICTION.md were SHA256-frozen before first run. The hand predictions 3+2+1+0=6 and 7*7+3=52 were right; the guessed nested primitive and repeated local reference grammar admitted and generated C as predicted. Both tool invocations exited 0; both streams exited 0 in every receipt, no stderr, no first difference.

| case | observer | result | exact compared bytes | lines | identical full-stream SHA256 |
|---|---|---:|---:|---:|---|
| recursive shelf | ordinary | 6 | 115001 | 43 | cd185e7ad8e3d1d90a7bde0ec7a949aa78ca92d043c630f3bf0e2ff2a024bff7 |
| recursive shelf | linked-exact | 6 | 115222 | 43 | 2008b3eb20c2c75100c8976fcb5db740b03a6daf3b716d14d0f5cf91f568d24b |
| own nested square | ordinary | 52 | 15812 | 7 | 90241b53324f045589ce34363e5c62062c1e0d372718e61feca317a2f195def9 |
| own nested square | linked-exact | 52 | 15891 | 7 | f43f9dd54d1bf79eacea70ae5126950a24bad5568fbd01647f93b0c820014d50 |

All four MATCH receipts are retained as safe digests/counts/results only, not raw records. Source+compiler receipt hashes also retained. No exact debit was forecast; a digest equality is not independent semantic validation of each event. Both tested mathematical answers independently agree with hand prediction.

## Page-only limitations / nits

- Page's bound shelf command suffices with supplied artifacts and tool locations. It does not teach authoring a program or data/grant JSON; I needed source template examples and inferred `mul`, repeated local reference and nested primitives. Recommend a link to the exact bound minimal templates and one short expression example, plus wording that --observer both prints two receipts (page currently says one receipt). Default a4-pair is not named in the page, though script exposes it as default; useful to say it explicitly for readers comparing starts.
- The page provides a general procedure, not independent proof of a compiler's correctness. The script builds projected regular OCaml reference source and production C via bound POSIX transport, not installed or accepted C. It does not perform machine-code check, Windows gate, PE/image/plan/live evidence or Windows installation qualification. Those remain NOT RUN. No larger inputs, other toolchain, refusal/stop/fault or timing performance claims tested by this independent reader.
