# 0246 · Ordinary 32-bit-word multiplication

**PARTIAL — paper candidate and bounded healthy value evidence only.** All 22,825 healthy ordered pairs agreed with an independent Python integer oracle, and the mathematical normal-path bounds/invariants held. The standalone C draft is author paper text, not a compiled or integrated runtime postimage. No target C execution, native/physical proof or complete reached-phase/observer evidence exists. No unsupported E3 operation or compiler/source change is claimed.

## What is delivered

- SOURCE: all six exact public files match INPUT_BINDINGS.json, including the pinned E3 edition, existing runtime natural source/header, evaluator Mul/Result source and 0243 author report. 0243 acknowledged lacking a C postimage and physical proof (REPORT.md 25–34). The new candidate is likewise **not** a production postimage; its full draft is in mul_candidate.c.txt.
- PROPOSED: FREEZE.md fixes the caller contract and panel before the run. The mathematical proof and paper review are PROOF.md. In particular, for base B=2^32 the maximal sum is (B−1)^2+2(B−1)=B^2−1. The final row carry destination is unmodified by all preceding rows/steps and is initially zero. Representation, checked capacity, every normal subscript, induction, trimming and signedness/conversion boundaries are addressed there.
- SOURCE (executed desk evidence): DESK.json contains the exact results of the frozen script. PRE-RUN.sha256 records hashes of the three frozen files. COMMANDS.md gives the serial capped run. No second model fit or adjustments followed the run.

## Frozen observations

| Panel | Healthy ordered pairs | Zero products | Product steps | Init writes | Row carry stores | Nonzero inner carries | Nonzero row carries | Final top nonzero | Trimmed cases / words |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Random, lengths 1–12 | 7,200 | 0 | 304,200 | 93,600 | 46,800 | 304,200 | 46,800 | 7,200 | 0 / 0 |
| Canonical alphabet, lengths 1–3 | 15,625 | 249 | 119,025 | 86,250 | 43,125 | 67,315 | 27,085 | 11,873 | 3,752 / 4,192 |
| Total | 22,825 | 249 | 423,225 | 179,850 | 89,925 | 371,515 | 73,885 | 19,073 | 3,752 / 4,192 |

Separate 1,250 empty-length **logical classifications** were rejected by the representation domain (50 for each of the 25 length pairs with at least one zero length among 0..12). No invalid arrays or target calls were constructed for those classifications. They are not product tests or pointer/length fault experiments. The canonical one-word zero participates in the exhaustive alphabet panel. The alphabet has 5 one-word, 20 two-word, and 100 three-word arrays, yielding (5+20+100)^2=15,625 ordered pairs. For positive-length random panel there are 12²×50=7,200 cases. The panels may overlap in values.

Largest reached Python-model accumulator: random 18,404,783,107,440,514,954, alphabet 18,446,744,073,709,551,615 (the exact 64-bit bound). Counts of pairs with maximum capacity occupied are 19,073; 3,752 have zero final top word and trim. "Carry" counts are numerical nonzero carries after individual multiply-add steps, numerical nonzero carry stored at each completed row, and nonzero terminal highest word after the last row, respectively; they are not hardware flag counts. Random words all happened to carry under these particular numerical counts; the deliberately small/extreme alphabet covers zero and nonzero carries as well as trimmed and full-width results. No oracle mismatches; all reached intermediate range, canonical-array, row invariant and count assertions passed.

## Source standing and what is missing

SOURCE: MUL.md 3–15,17–21 separates header-only quote, funded size pass, construction check, private staging and commit; exact prices/layout remain trial. E3/EDITION.md 9,15,19–48 covers add/sub/compare rather than a multiply row. Current source a1_nat.c 29–40,75–114 and a1_nat.h 5–14 are existing word/size/add/sub precedent only. RESULT.md 9–13 makes result-check acceptance a later, separate outcome. The emitted binary logical width, incurred price and reached-phase witnesses are not equal to this candidate's physical word capacity and loop counts.

INFERENCE: ordinary schoolbook arithmetic is sufficient for this bounded candidate value contract. Source's ordered aliases can require a different caller adapter; current draft explicitly assumes disjoint arrays, so it does not solve representation aliasing or staged-reference provenance. A correct product does not establish the source's two-scan protocol, charge or publication behavior.

Missing (hence **PARTIAL**, not accepted implementation):
1. No target C compile, native runtime or integration, machine execution, ABI/target confirmation, installed compiler comparison, real object extent/allocation/alignment/lifetime or physical-state proof. The normal-path paper proof remains conditional on caller and type premises; a Python list is not a C object.
2. No source-level Mul admission/price/size/phase implementation, actual immutable-reference/alias handling, hold/abort/commit or record provenance, checked-result validation, private or public observer-byte replay. No new E3 row or observer claimed.
3. No invalid pointer/state or capacity tests, extreme-length/resource experiments, fault or mutation campaigns; no claim of coverage of such controls. Empty-length logical classifications do not exercise a compiled guard. No benchmark or optimisation result.
4. Independent review, target qualification and installation are separate and pending. The output is author evidence scoped to ordinary mathematics and an uncompiled stand-alone paper draft.

**Post-run annotation only:** mul_annotated.c.txt is the preferred paper draft with loop invariant comments added after the mathematical run; removing precisely those five comment blocks restores the frozen mul_candidate.c.txt byte-for-byte. The frozen original, model and panel remain untouched; no native execution or additional experiment.
