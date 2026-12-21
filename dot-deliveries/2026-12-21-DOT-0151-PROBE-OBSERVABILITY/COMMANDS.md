# Reproduction and limits

All work was serial and used CPython's standard library. Actual tools: Git 2.56.1, Python 3.12.16, GNU SHA-256 coreutils 9.7, GNU Bash 5.2.37(1)-release. The two logs carry actual UTC times from date and Python UTC, not inferred timestamps. The extraction session used a local copy of the public repository, not any unpublished workspace. The local clone label in the log has been generalized; no paths in the source or descriptors were followed.

To prepare inputs, obtain the exact commit from the public repository. The extraction executed locally equivalent blob commands with a no-checkout clone. Use the adjacent delivery directory as the location of the provided files:

    git clone --no-checkout https://github.com/Gregory-Cross/LoomLang.git public
    pin=928720a550f0a51cc93b88a417163b16562f5a94
    git -C public rev-parse --verify "$pin^{commit}"
    mkdir -p inputs
    ulimit -v 1048576
    python3 -B -c 'import json; from pathlib import Path; print("\n".join(x["sha256"]+" "+x["path"] for x in json.loads(Path("delivery/INPUT_BINDINGS.json").read_text())["inputs"]))' |
    while read -r hash path; do
      mkdir -p "inputs/$(dirname "$path")"
      git -C public cat-file blob "$pin:$path" > "inputs/$path" || exit 1
      printf '%s  %s\n' "$hash" "inputs/$path" | sha256sum --check --strict || exit 1
    done

Exact model invocation used for MODEL-RUN.log:

    set -o pipefail
    (
      set -e
      ulimit -v 1048576
      date -u +%FT%TZ
      python3 -B delivery/check_observability.py --inputs inputs --delivery delivery
      date -u +%FT%TZ
    ) 2>&1 | tee delivery/MODEL-RUN.log

The program independently rechecks all six byte digests and lowers RLIMIT_AS to no more than 1,073,741,824 bytes. It writes OBSERVATIONS.json and ADMISSION-TREES.json only; rerun into a copy if retaining the sealed bytes unchanged. The nominal constraints are 256 expressions per ordinary case (including each derived checked variant), 16,384 attempted alterations/controls overall (infeasible attempts count against the limit), and 64 compressed controls. A cap stops the model with CAPPED; the recorded whole run hit none. The checker requires its predictions and all selected descriptor expectations to agree before it writes an output. A missing premise or unavailable execution is labeled NOT RUN rather than treated as a pass.

Ordinary observation ledger: verify gives the first modeled internal gate or bypass/pass/infeasible. The shadow projector deliberately does not inherit internal failure. Modeled expect is match/mismatch only if the actual modeled path reaches comparison. Infeasible edits are listed but not instantiated. For witness addresses, a definition number plus child-index path identifies an expression; trailing labels identify the specific endpoint, coordinate or change. Actively edited fields and their before/after values are listed row by row; no compiled objects were modified.
