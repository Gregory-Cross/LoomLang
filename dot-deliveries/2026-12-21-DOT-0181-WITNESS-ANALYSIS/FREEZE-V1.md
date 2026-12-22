# First-model freeze: B6 and B8 predictions
**SOURCE.** The model read only the 12 pinned rule pages and the two public start arrays. It did not read the expected B6 answers, historical streams or B8 answers. Source files were acquired individually at LoomLang commit d968c41c08ddcfb0baa74b6c0176d9daa8569baa and SHA-256 verified before use. Data paths and verified hashes will be in INPUT_BINDINGS.json. CASES-ANALYSIS-CHOICE.md is deliberately absent until this freeze is recorded.

**INFERENCE.** Independent desk predictions for 38 B6 starts × two observers and 51 B8 starts × two observers. A B8 Divmod prefix is modeled only until a reached unbound Divmod quote, where outcome is NOT RUN (this card asks about comparison and does not bind the Divmod row). B8 wrong-kind comparison is conditional on the implied contextual tariff, clearly marked. Compare digit evidence uses a valid digit-proof form, not an estimate of any implementation's chosen path. No raw record-byte or native equivalence is asserted.

Commands (relative to this packet's directory):
    ulimit -v 1048576
    python -B model_v1.py ../inputs/reference/ocaml/b6-program-starts.json B6-PREDICTIONS-V1.json
    python -B model_v1.py ../inputs/reference/ocaml/b8-program-starts.json B8-PREDICTIONS-V1.json
Python 3.12.16, serial, 512 syntax reaches / 64 modeled non-tail frames per purchase. Freeze clock:
2026-12-22T02:43:39Z
