How to run these again. They need the folder `tools/` and `textcheck.py` of `cloud-deliveries/2026-12-23-text-checker` at `35e28286` beside them, the evaluator built by `linux-quickstart.py`, gcc, and `LOOM_REPO`, `LOOM_WORK`, `LOOM_EVALUATOR` as its `lab.py` says.

- `probe.py START TEXT CHECKER`: the checker, the evaluator and the compiled image on one text
- `panel.py CHECKER stored CORPUS` or `fresh FIRST N --run K`: right texts; `corpus.py` of that folder makes CORPUS
- `tokens.py CHECKER NAME...`: every token replaced, on `bases/NAME.json` and `.c`; it takes its cuts from `checker0.py`, the file as delivered
- `walks.py CHECKER FIRST N`: many changes of cells, one after another
- `deep.py CHECKER CORPUS`: what the image does where the checker says 64 frames
- `holes.py CHECKER FOLDER...`: `probe.py` on a whole folder
