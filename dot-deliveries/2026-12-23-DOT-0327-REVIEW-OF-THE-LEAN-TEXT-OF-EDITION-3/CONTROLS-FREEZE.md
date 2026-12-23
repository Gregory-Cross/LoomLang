# Ten independent safe check controls (frozen before execution)
No native build or evaluator mutation, no guard/security/ownership alteration. Isolated copied checker fixtures use exact public source scripts, a single real bound quotation / two pin pages, and a deterministic benign stub standing in for Lean/check build output. Tests concern checker contracts only; passing stubs is not a Lean theorem or executable proof.

- Q1 wrong word in one proper E3 quotation: reject.
- Q2 malformed SOURCE path colon marker without quoted sentence, alongside a valid quote: predict current false pass; require explicit reject instead.
- P1 changed edition byte with original pins: reject.
- P2 changed descriptor byte with original pins: reject.
- B1 missing proof keyword in a harmless illustrative definition, lexical checker only (no Lean execution): reject.
- B2 synthetic audit output says zero theorems but exit0; test pure build-wrapper contract: predict current false pass, require pinned nonzero count (not a demonstrated kernel fault or actual Audit.lean content).
- C1 fixed expected answers altered by one benign returned value (same counts): reject, even if identity/ending counts unchanged.
- C2 custom empty input list with stub empty output: predict current false pass under --starts, require reject before subprocess.
- C3 one normal returned answer mislabeled as another start, exact remaining answer objects unchanged: predict current false pass, require actual named answer binding.
- C4 same full answer objects but missing final LF in synthetic e3run output: predict current false pass, require complete output framing.
Controls: proper quotation, exact pins, synthetic pinned audit-count marker, original fixed expected stub normal output. Then separately freeze proposed corrections and repeat same suite, no changed predictions or native claim. If reader available, independent replay three benign Q2/C2/C3 cases without reading author's outcomes first.
