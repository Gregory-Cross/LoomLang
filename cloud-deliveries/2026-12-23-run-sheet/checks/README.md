# The scripts behind the results

They are evidence, not a product. Most expect this layout in one scratch folder and are started from there: `old/` and `new/` with the two tools, `work/` with the tree of 875e89ad, `loom-linux/` with the evaluator that `linux-quickstart.py` builds from it, `atk/` with the `attack_` files without that prefix, and `r1/`, a folder made with the short tool from `first.json`.

| Script | What |
|---|---|
| `real_runs.py` | takes every program start of the 13 suites and of edition 3's test set through a pipe: `corpus.pkl` |
| `build_corpus.py` | the same for files that you name: the mixed starts of editions 1 to 3, and the starts of the edition 4 draft |
| `corpus_new.py` | runs all of them through the short tool. Needs the same bytes and the right word for each |
| `author_on_real_runs.py` | the author's inspection over the same runs |
| `attack_all.py`, `attack_drive.py`, `attack_player.py` | 42 mishaps, on both tools |
| `attack_real.sh`, `attack_sig.py`, `hunger.py` | a full disk (needs root), signals to the tool, limits on the real evaluator |
| `author_tests.py` | the author's own players, on the short tool |
| `plant.py` | plants 41 faults in the short tool, one at a time, and runs its tests |
