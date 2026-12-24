# To run everything again

Linux, Python 3.11 or later, gcc. Nothing here changes a file of the repository.

~~~
python3 textcheck.py START.json PROGRAM.C          one text: 0 ACCEPT, 1 REFUSE, 2 OUTSIDE
~~~

For the tools make a copy of the repository and the evaluator. `apt-get install ocaml-nox` gives OCaml 4.14. The script `build_evaluator.py` is on `claude/cloud-2026-12-23-compiled-certificate`, in the folder `checks` of its delivery.

~~~
export LOOM_REPO=COPY LOOM_WORK=SCRATCH LOOM_EVALUATOR=OUT/evaluator PYTHONDONTWRITEBYTECODE=1
python3 build_evaluator.py OUT
python3 tools/corpus.py COPY corpus.pickle         all starts of edition 3 in the repository, with the emitter's texts
python3 tools/right.py corpus.pickle               -> results/right.txt      1 s
python3 tools/drawn.py 1 1000 --run                -> results/drawn.txt     35 s
python3 tools/faults.py --run                      -> results/faults.txt    35 s
python3 tools/free.py 1 250                        -> results/free.txt      30 s
python3 tools/free.py 251 700 --merge              -> results/merge.txt     40 s
python3 tools/weaken.py                            -> results/weaken.txt    70 s
python3 tools/facts.py                             -> results/facts.txt      4 min; with K6 K9 only these facts
python3 tools/attack.py                            -> results/attack.txt    70 s
~~~

`tools/lab.py` and `tools/shim` (stand-ins for two Windows headers) are copies from that same branch, unchanged. `tools/random_starts.py` comes from there too. Texts are compiled with gcc 13 at -O1. Seeds 2001 to 2100 of `drawn.py` also ran at -O0, all equal. The project builds with -O0 on Windows: NOT RUN.

**Lean.** Copy `reference/lean/E3` to a scratch folder, put `lean/Text.lean`, `lean/TextProof.lean` and `lean/TextExamples.lean` into its `LoomE3`, then `lake build LoomE3.TextExamples` (10 s) and `python3 lean/faults.py FOLDER` (80 s). Run here with Lean 4.33.0 from conda-forge. The repository's version is 4.34.0: NOT RUN.
