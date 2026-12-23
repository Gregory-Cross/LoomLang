# Tools
Standard-library Python and OCaml 4.14.1. All output of my runs is in results.txt.

| File | What |
|---|---|
| alive.py | my evaluator of the page's programs, with four rules for the size of an open call |
| blind_ev.py | an evaluator by a separate reader who saw only the contributor's page (`--visits=event` numbers a visit at its event) |
| gen.py | draws programs; seeds from 5000 on: calls by rules on formed arguments; `wild`: wrong kinds too |
| hand.py | the programs of 01-hand.md, checked against the numbers frozen there |
| e3.py | the page's format to an E3 start, and one run of an evaluator image |
| panel.py, wild.py, tally.py | the models and the image on drawn programs |
| faults.py | plants one fault at a time in alive.py |
| suites.py, off.py | unpatched against patched image, switch off |
| axes.py | order of the limits, planned stops, repeating with the peak |
| cost.py | time, memory, shared operands |
| rewrite.py, policy.py | the four rules compared |
| call-rule.patch, hold-peak.patch | on top of the contributor's live-trial.patch, for experiments only |

Images: stage `reference/ocaml` with `run.py`'s own `stage_sources` (regular switch), add the module Compat of dot/0302 (`List.find_index`, `List.filter_mapi`), compile in the order nat json json_in probe_switch core resolved_graph arithmetic program admission driver with `-open Compat`. base = no patch, trial = live-trial.patch of dot/0464.

    python3 panel.py 0 1000 TRIAL blind_ev.py 0459/model.py 0459/reader.py 0344/model.py > panel.jsonl; python3 tally.py panel.jsonl
    python3 suites.py REPO BASE TRIAL; python3 off.py REPO BASE TRIAL 200; python3 axes.py TRIAL
    python3 cost.py BASE TRIAL time|memory|shared; python3 rewrite.py TRIAL; python3 policy.py 600 CALLRULE
