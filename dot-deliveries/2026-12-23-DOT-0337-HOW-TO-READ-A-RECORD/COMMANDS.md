# Reproduction and standing
SOURCE: all 166 declared inputs checked by SHA-256 and byte length (INPUT-CHECK.log).
Run on Linux by Dot, using the regular reference evaluator prepared and rebuilt by the coordinator from exact card base cb15f11581c51b7ef87a05d9788ffefd95e1704a; actual ELF c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad. The same 0302 workshop official OCaml 4.14.1 toolchain, with previous Linux List API compatibility shim only; no evaluator source edit. For other machines, rebuild from the exact base under the sealed workshop instructions. This is not an installed or accepted run.
In a fresh scratch area with q0337/inputs exact public bytes and workshop-base3332/build/evaluator and loom-workshop-r5/build.lock prepared:
```sh
mkdir -p q0337/delivery q0337/work
python -B q0337/delivery/prepare.py
python -B q0337/delivery/capture.py
python -B q0337/delivery/translate.py
```
capture.py runs four one-at-a-time children using flock, address space 1GiB, FS cap 2MiB per redirected stream, wall 5s each. Actual four exits 0, no caps or stderr. Translate uses only the frozen specimen facts: tuple is first distinct miss and only formation; delete two old interned:false flags for each funded observer. Cut has no formation; bytes unchanged. Translation is narrow declared display conversion, not the unbound 0307 program or new evaluator.
To run the (only ten-line) tutorial arithmetic check on a trusted local copy from delivery:
```sh
cd q0337/delivery
python -B check.py tuple-linked-exact.jsonl
python -B check.py tuple-edited-copy.jsonl
```
Actual author check children shared the same lock, 1GiB inherited cap; good exit0, intentionally altered output-copy exit1. The script is not a record verifier. No actual mutation or unsafe operation was run.
