# Edition 5's limit on live memory

[REPORT.md](REPORT.md) first. For the owner: [OWNER.md](OWNER.md).

| File | What |
|---|---|
| BEFORE.md | what such a limit is good for, written before reading |
| FOUND.md | questions nobody asked, what a wrong choice costs, how much work |
| PAGE.md | the rule, in the form of an edition's page |
| THEOREM.md | what makes it worth having, and the measured storage |
| trial/ | `1-room.patch` (the evaluator, PROPOSED), the second counter `blind.py` with its author's CHOICES.md, and the checks |
| room/ | probes and counter for compiled programs |
| results/ | what the checks printed |

To repeat the trial: main 9100b7f with the ten patches and the eleventh of `last-form`, in a scratch copy; `git apply trial/1-room.patch`; `trial/build.py TREE OUT` for the tree with
and without it (OCaml 4.14; it doesn't check the digest of `program.ml`); then `examples.py`, `trial.py`, `compare.py`, `plants.py`, `plant-evaluator.sh`, `ways.py`, each with its usage in its head.
`drawn.py` needs `tools/gen.py` of `claude/cloud-2026-12-24-memory-page`; `room/measure.py` needs `1-linux-compile.patch` of `ramsey-compiled` and `alive.py` of `show-alive`.
