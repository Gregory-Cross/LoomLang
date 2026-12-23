# Reproduce under Linux caps
Source inputs are fixed public bytes in ../inputs; compare INPUT_BINDINGS.json before use. Scripts use relative paths to prior workshop and draft executables, verify SHA in native.py. Existing lock ../../loom-workshop-r5/build.lock. From delivery:
ulimit -v 1048576
python -B build_library.py
timeout 180s python -B panel.py
python -B native.py freeze
timeout 240s python -B native.py run
python -B matrix_extra.py freeze
timeout 120s python -B matrix_extra.py run
python -B offset.py freeze
timeout 180s python -B offset.py run
python -B audit.py
timeout 120s python -B recheck.py
python -B builtin.py
The logs in delivery retain original captures and corrected audit. 1GiB address limit,12s per native child,64MiB stream cap; serial lock released each child. Public prior 0373 BUILD-COMMANDS.md describes exact source patch/build order. No source rebuilt here because all preimage/patch hashes match and existing binary hash checked. Model before actual schedule. Archives are exact lossless xz/base64 parts, concatenate in order decode/decompress, check raw byte count and sha256. No private inputs and no installed run.
python -B extra_power.py freeze
timeout 120s python -B extra_power.py run
The signed proof alternative offset.py follows separately supplied independent reader proof, not initial candidate replacement. For FROZEN.sha256, LAWS-R0.md is the original LAWS.md bytes before a citation-only clarification.
