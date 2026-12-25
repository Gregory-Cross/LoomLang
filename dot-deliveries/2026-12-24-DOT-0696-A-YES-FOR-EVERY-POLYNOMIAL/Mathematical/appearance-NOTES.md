# Source appearance join (H parametric)
SOURCE: 0685 exact prior manifest SHA256 7dcb91100fc871b38263770d6431181369810749fcb0323592dbe718420752fe, bound by current 0692 input lineage. Prior cache copies checked against its entries:
- Source/PolyMain685.lean 45b40cdef367a4c3ae23115df36edc1a45ad759625e93442b56013efd9603931
- Source/PolyFinal685.lean a7ff23d1d22b7809c837cd5afcb622ae107398c5f53fca92943e365400b57eab
- Source/PolyRawFinal685.lean 3c9e0be8f9bf727c157b0f14dc551c8a5aaf91791209ac113103f945ee91ece6
- Source/Missing685.lean 4a7f5169e481d95bd4df7b3aeb0b64b116e1c3b42bea0f692925de22623b7ef3
- Source/PolyValid685.lean 2883980b4135f12cebe9dc3032044f631b9dd71d52c9f970271235ef6e94b99e
Current bound 0689 and 0692 manifests also hash-matched; seven source member hashes in appearance-bindings.log.

INFERENCE: Nothing in grouped lifts or the field facts requires the tight H. Facts696 abstracts over H but preserves all prime trial, digits, valid factor list, and subgroup coverage obligations. The changed B and N are derived from the same H. The source chosen subset degree is bounded by half the original degree, then the coefficient-height premise applies. The modular congruence, exact centered evaluation and true factor evaluation produce a dividing subgroup; existing noSubgroupDivides disproves this from the actual helper-16 result.
Kernel: Appearance696.noFactors696 is the H-parametric statement; five audited declarations use only standard axioms. R0 had spacing and namespace fixes; R1 exit 0. Shared lead lean.sh held the build lock, 8GiB VAS, 150s timeout, Lean -j1. No evaluator operations in this mathematical subtask. The main extraction and actual candidate source correspondence remain separate.
