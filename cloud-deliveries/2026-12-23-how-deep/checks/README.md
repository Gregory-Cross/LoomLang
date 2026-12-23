# The checks

Needs gcc, Python 3.13 and OCaml, and for Windows mingw gcc and wine. Nothing writes into the repository. Set once:

- `LOOM_TREE`: a copy of the repository with the patch, `LOOM_OLD`: one without. For certificates both need the eight patches of the seven operations: those of claude/cloud-2026-12-23-seven-in-todays-evaluator (1, 1-pins, 2, 2-pins), then 1 of claude/cloud-2026-12-23-review-of-compiled-seven, 2 and 3 of claude/cloud-2026-12-23-seven-in-compiled-programs, and 4 of the review.
- `LOOM_WORK`: a scratch folder. `LOOM_EVALUATOR`: what `LOOM_REPO=COPY build_evaluator.py OUT` made.
- `LOOM_GEN`: the folder `tools` of claude/cloud-2026-12-23-compiled-rules-compared. `LOOM_RUNNER`: the folder `checks` of the review branch above. `LOOM_DOT`: the contributor's deliveries, each under its number.

| Command | Question |
|---|---|
| `frames.py`, `margin.py [windows]` | how many bytes a frame takes, and all the rest |
| `guard.py 0 100`, `guard.py 0 8 plants`, `wall.py` | does a run end cleanly at the limits |
| `before.py 0 200` | are the records what they were |
| `primes.py 33 50` | the certificates |
| `options.py`, `reserve.py`, `windows.py` | the other ways, and Windows |
| `survey.py` | how deep the examples go (8 minutes) |
| `make_deep.py OUT` | writes the table of the kept test |
| `repo_tests.py OUT COPY ..` | the repository's own tests |

`plant_frames.py` wants `W` with a copy `t3` that has both patches. The comparison of the older editions used `older_text.py` of claude/cloud-2026-12-23-seven-in-compiled-programs. `build_evaluator.py` and `shim/` come from there unchanged.
