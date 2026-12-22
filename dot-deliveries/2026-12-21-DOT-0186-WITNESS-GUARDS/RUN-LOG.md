# Replay and limits

**EVIDENCE.** For this delivery, arrange the still-unchanged public inputs at the exact pin under a sibling `inputs/` preserving repository paths. The only machine input required by these checks is `../inputs/reference/ocaml/b15-program-starts.json`; the specification sheets ground the hand work and the model. Commands below are for the delivery directory in a scratch copy, not a repository or installed evaluator. The replay preserves the blind predictions rather than overwriting them.

```sh
ulimit -v 1048576
sha256sum -c FREEZE-V1.sha256
sha256sum -c MUTATION-FREEZE.sha256
sha256sum -c SUPPLEMENT-FREEZE.sha256
python -B model_v1.py ../inputs/reference/ocaml/b15-program-starts.json V1-REPLAY.json
cmp V1-REPLAY.json B15-PREDICTIONS-V1.json
python -B check_hand.py
python -B score.py
python -B summarize.py
python -B supplement.py
python -B independent/compare_frozen.py
python -B independent/compare_proposals.py
```

**EVIDENCE.** Serial standard-library Python, 1 GiB virtual-memory limit, logical per-run ceilings of 192 attempts and depth 48, possible paper set ceiling 1,100 documents and combined execution ceiling 160,000 model purchases. The recorded main campaign made `(84+956)×(1+138)=144,560` model runs. The 956 paper observer runs are not installed/registered starts. Eight baseline paper purchases were deliberately **NOT RUN** after a nonpooled result lacked a map premise; each variant comparison with one of those is counted as `!`, not caught and not an error or timeout. No fixed run was NOT RUN, no model exception escaped, and no deadline or memory/attempt/depth cap was hit. The supplement executed three narrowly targeted variant pairs and three formation controls after its separate freeze; it is excluded from the main denominator.

**Channel/record notes.** `campaign/DETAIL.jsonl` records one row per variant, in deterministic catalog order. Each row has the fixed vector in schedule order, channel counts, and earliest observation by channel. `.` means no difference in the compared projection/evidence, `!` is scoped NOT RUN and `E` would be an execution error, not a detection. A named witness document is the paper template with the specific compared grant and selection; most fixtures have original grants as well. Documents with malformed verdicts or domains distinguish tool/document classes only; no installed error string or launch is claimed. Unchanged manifests, records and values are not independent actual captures.

**Independent copy.** The included independent model and comparison wrappers change only input/output paths for replay in this layout. `independent/PROPOSED-STARTS.jsonl` packs the independent author's own prospective documents; `python -B independent/make_controls.py` regenerates the individual X-documents in the copy. The two comparison scripts check the first model's frozen results and paper projections without calling that first model.

**Source standing.** SHA lists in this delivery are the internal experiment integrity seals, not approval to run repository scripts or install these fixtures. Any final input and output bindings provided with the queue report are separate.
