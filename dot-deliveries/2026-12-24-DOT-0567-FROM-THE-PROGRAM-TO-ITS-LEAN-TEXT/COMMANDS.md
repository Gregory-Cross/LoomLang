Linux by Dot, Python3.12.16, Lean4.34.0 core release commit293d5d0c0c3f3dded4688b3ccd6a33939ac5102b. Fresh source modules from explicit E3 Value, Program, Price, Run, Width, Total, Allowance, Refused, Admission, Rules; Shelf/Meaning.lean new-file postimage extracted from explicit 01-value-of-a-program.patch without edits. No other dependency from unrelated patches; preceding patch list changes no imported module. Full patch train installation/build NOT RUN, no fuzz, no main changes.
Each run under one shared heavy slot, virtual memory 4GiB, Lean -j1 -s8192, time limit120 seconds each. Panel total process cap480 seconds. Obtain exact source paths from INPUT_BINDINGS. Compile the dependency sequence with lean -o module.olean module.lean and LEAN_PATH containing that scratch source/cache tree. Then:
- python -B generate.py /bound/examples/NN-name/program.json PNN.lean
- python -B read_json.py /bound/examples/NN-name/program.json > expected
- python -B check_equations.py /bound/examples/NN-name/program.json >> PNN.checked.lean after copying PNN.lean to PNN.checked.lean
- lean -j1 -s8192 --run PNN.checked.lean, split leading diagnostic lines from exact printer stdout. run_panel.py automates.
- concatenate P12.lean and Use12.inc; lean the combined source.
- concatenate loop.lean and LoopProof.inc; lean combined source.
- mutations.py generated-dir examples-root lean-binary
- For generated P12 only, concatenate its two .part files byte-for-byte in order to obtain the single original Lean text. All other P*.lean are directly supplied. SHA in TABLE.json.
