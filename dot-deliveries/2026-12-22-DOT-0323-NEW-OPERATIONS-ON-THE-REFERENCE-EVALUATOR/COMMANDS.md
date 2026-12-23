# Reproduction
All input paths in INPUT_BINDINGS.json are public Git object locations at full commits, hashes before use. In new scratch folder with authorized public bare checkout containing feefe95b:
    python -B delivery/stage.py PUBLIC_BARE_REPO patched
    python -B delivery/apply.py
    python -B delivery/stage_regular.py
Use bound 0302 evaluator/build.sh (read full script) with prepared directory, official prefix, fresh patched-build, shared LOCK. It serializes via flock, 1GiB AS, same compatibility List functions/module link order. No compiler/m2 stream script patch or Windows source/image claims. SOURCE_LOCK and REGULAR_SOURCES verified before build; native ELF hashed.
From delivery with exact prior staged input directory:
    python -B bank.py
    sha256sum -c FREEZE.sha256
    LOOM_LOCK=LOCK bash -c 'ulimit -v 1048576; python -B replay.py --exe ../patched-build/evaluator --arm patched'
    python -B review_selection.py
    LOOM_LOCK=LOCK bash -c 'ulimit -v 1048576; python -B replay.py --exe ../patched-build/evaluator --arm peer'
    LOOM_LOCK=LOCK bash -c 'ulimit -v 1048576; python -B records.py'
    LOOM_LOCK=LOCK bash -c 'ulimit -v 1048576; python -B diagnostic.py'
    python -B summarize.py
Run in disposable copies so frozen ledgers not changed. bank.raw(r) yields exact raw bytes and verifies SHA/length; key = card/kind/key/observer. Patched argv EXE BATCH/START OBSERVER program-stdin BYTES, raw exact stdin; peer node --jitless --max-old-space-size=128 E4_SCRIPT OBSERVER. Peer file hash verified every replay interpreter import. Shared lock max200 cheap purchases/~5s active, finish already begun child. wait4 per-child actual wall/cpu/RSS, RLIMIT_AS1GiB, FSIZE128MiB+1, no core dumps, 30s timeout. Outputs read line-by-line; raw SHA and sizes before dropping files, selected paired full raw streams scratch (caps protect); tiny raw T10 files delivered. records.py uses content hashes from pool and Stage, normalizes references and removes only interned/alias markers, preserves every other field and line order, reports first observed differences and capped distinct path classes. Independent tenth reader uses its own parser. Budget and frontier not-runs never interpreted as failure/success. 
