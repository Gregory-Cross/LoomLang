Public base49c09ddd647938657351d35596f18ebc79bb8036; all132 staged bytes verified. Local regular builds use exact bound run.py staging (stage.py derived source locks only for candidate postimages), workshop build.sh and official existing OCaml4.14.1, bound List compatibility. For peer scope: patch1 plus exact run.py hunk of2, for last add3 plus exact run.py hunk of4, zero fuzz, named patches from db0e…; no unbound pin files or accepted image renewals. For independent site/defs/distinct/lexical/branch patch, use exact program.ml base, apply corresponding patch -p1 --fuzz=0, decode/stage with stage.py; all separate. Combined3/4/5 patch composition on original base. Source scripts make_patches.py, add_lexical.py, add_branches.py. Build each with bound workshop script PREPARED PREFIX FRESH_BUILD_DIR SHARED_BUILD_LOCK under1GiB; all child builds serial. 
Draw and timing:
    python -B delivery/draw.py CARD_DIR
    python -B delivery/run_draw.py CARD_DIR SHARED_LOCK OLD SITES DEFS DISTINCT COMBINED3
    python -B delivery/run_draw_scope.py CARD_DIR SHARED_LOCK OLD SCOPE_INDEX COMBINED4
    python -B delivery/finish_draw.py CARD_DIR SHARED_LOCK OLD SITES DEFS DISTINCT COMBINED3 SCOPE_INDEX COMBINED4 BRANCHES COMBINED5
    python -B delivery/suites.py CARD_DIR PUBLIC_BARE_REPO OLD OTHER_IMAGES...
    python -B delivery/branch_controls.py CARD_DIR
    python -B delivery/run_branch_controls.py CARD_DIR SHARED_LOCK OLD BRANCHES COMBINED5
    python -B delivery/timing.py CARD_DIR SHARED_LOCK OLD
    python -B delivery/timing4.py CARD_DIR SHARED_LOCK OLD
    python -B delivery/timing5.py CARD_DIR SHARED_LOCK OLD
All children1GiB,12s,64MiB actual capture max, shared exclusive lock, finite outer time budgets in FREEZE files; run summaries include input hash, actual output hash/length, stderr hash/text, exit and fault. Continuation inherits resource limits rather than preexec per child; exact same limits. Timing images separately patch only staged program.ml via phase.py; not ordinary evaluators. Sys.time CPU subphases, wall stopwatch separate, and actual stdout equality verified.
