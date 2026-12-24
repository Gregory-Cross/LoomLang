How to run these again. They take the folder of `look.py`, the author's folder `a/` and, where named, a checker. Set `LOOM_REPO` (a copy of main), `LOOM_WORK` (an empty folder outside), `LOOM_TOOLS` (`tools/` of `cloud-deliveries/2026-12-23-text-checker` at `35e28286`) and `LOOM_EVALUATOR=/none`: the evaluator is never asked. gcc is needed.

`near.py` neighbours of each kind; `pairs.py` two to four random changes at once; `edge.py`, `edge2.py` the longest line; `margin.py` the lines that are prepared and not printed (it needs a runtime that writes their lengths, `H` in `prepare_stop` and `P` in `event_step`); `steps.py`, `ratio.py` the steps; `frame.py` frames with many arguments; `four.py` edition 3 on edition 4's tree; `stored.py` every stored start (the corpus is made by `corpus.py` of `LOOM_TOOLS`); `dots.py` names with a dot; `falseno.py` right texts with large numbers.

The checker as delivered at `dbe653fe` was made again from `checker.py` and `my-lines.diff`, backwards.
