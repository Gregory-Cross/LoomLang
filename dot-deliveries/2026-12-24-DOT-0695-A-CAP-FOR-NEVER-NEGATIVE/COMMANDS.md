# Reproduction and limits

SOURCE: Lean 4.34.0 core library only, Linux x86_64; OCaml 4.14.1;
GCC 14.2.0; Python 3.12.16. Versions in VERSIONS.log. Source input
base 245002522a91d8e6eb3c36109ffcab9914420c83; graph and adapter hunk
from two-certificates 26344396f715cb9a51c393e30e9aef17e329e802.
Verify every input first; INPUT-CHECK.json records 907 named inputs
matched. The actual graph is examples/program.json in this packet;
compare SHA-256 with the report. Do not substitute latest main.

## Lean
A precisely matched cache was reused only after verifying each
core source and its edition-3 borrows, plus the exact previously
bound source/object closure, from the 0687 binding. 
CACHE-CORE-VERIFIED.json and REUSE-SOURCE-VERIFIED.json record it.
For a fresh build the object search path must contain the E4 modules
from the pinned base; the borrow mechanism in the base's
reference/lean/E4/checks/build.py connects their E3 sources. No
mathlib. Build modules in dependency order as follows (set the
three variables to your own paths):

    export LEAN_PATH="$PUBLIC_E4_OLEAN:$PROOF_OLEAN"
    for mod in ExactBody23 Tariff23 Consequence23 GraphReader23 Program25 Tariff25 Data25 WidthMath Place25 Poly25 Square25 SquareBudget25 Main25 Whole25; do
      flock -w 600 "$SHARED_LOCK" bash -c 'ulimit -v 8388608; ulimit -t 120; exec timeout 150s "$@"' _ \
        "$LEAN_4_34" -j1 -s65536 -o "$PROOF_OLEAN/$mod.olean" "lean/$mod.lean" || exit
    done

The cache reuse avoids rebuilding core objects in this run. The
above is a dependency-order reconstruction from the independent
per-file commands, not a claim that a fresh full core rebuild
or independent reader ran. Bind25.lean is an additional ordinary
decoded-graph representation comparison, not a theorem about the
loader. Use the same lock/caps and run Lean without -o on that file.
CHECKED-MODULES.json specifies the modules that actually passed.

## Healthy exact-grant native panel
Use the public workshop's linux-quickstart.py (binding 0302) after
checking all file hashes. Build frozen E4 evaluator sources in a
new scratch directory, under shared lock, with a 4 GiB memory
bound and time bound. The only extra adapter step is extraction
of the bound squares hunk from the two-certificates
3-program-24.patch into an own scratch *copy* of examples/run.py.
No evaluator semantic change. No installed/Windows execution.
The bound examples/run.py helper supplies a per-child 1 GiB
limit, 30s wall limit, 64 MiB stdout cap and 1 MiB stderr cap.
The surrounding Python panel used 1 GiB, 150 seconds wall/120
seconds CPU, one shared heavy lock; no cap reached. It wrote
only summaries and hashes, not raw events. In a fresh scratch
directory, copy the panel generator there and generate the
ordinary 30 offers, then compare PANEL-FREEZE.json and every
offer SHA-256 before replay. The packet contains them already.

    python -B panel.py "$NEW_SCRATCH"
    # Use exact verified base input directory, extracted program, and built evaluator:
    flock -w 600 "$SHARED_LOCK" bash -c 'ulimit -v 1048576; ulimit -t 120; exec timeout 150s "$@"' _ \
      python -B replay.py "$INPUTS" examples/program.json "$E4_IMAGE" panel/*.json
    python -B model.py examples/program.json panel/*.json

replay.py creates the scratch adapter copy using exclusive creation,
so use a new scratch directory per replay. These commands apply
only to the supplied ordinary mathematical panel. Native records
are not retained in the public packet. No external parsing stress,
mutant probing or deliberately undersupplied/native limit runs were
attempted. For kernel audit read the individual success logs and
the explicit final theorem statements.
