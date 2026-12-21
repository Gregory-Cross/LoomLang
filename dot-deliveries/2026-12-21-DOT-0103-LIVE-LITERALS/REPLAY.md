# Portable instructions and command log, Card 0103

**SOURCE.** Named public source inputs only, using an isolated partial Git checkout without checking out/running any compiler file. Checkout commands from its separate scratch:

    export GIT_TERMINAL_PROMPT=0 GIT_LFS_SKIP_SMUDGE=1
    git -c init.defaultBranch=scratch init -q public-source
    git -C public-source remote add origin https://github.com/Gregory-Cross/LoomLang.git
    git -C public-source config remote.origin.promisor true
    git -C public-source config remote.origin.partialclonefilter blob:none
    git -C public-source -c credential.helper= fetch --no-tags --depth=1 --filter=blob:none origin 928720a550f0a51cc93b88a417163b16562f5a94
    git -C public-source rev-parse FETCH_HEAD
    for p in compiler/m2/OPEN-ITEM.md compiler/m2/compare.py compiler/m2/compare_controls.py; do
        mkdir -p "inputs/${p%/*}"
        git -C public-source -c credential.helper= cat-file blob "928720a550f0a51cc93b88a417163b16562f5a94:$p" > "inputs/$p"
    done
    sha256sum inputs/compiler/m2/{OPEN-ITEM.md,compare.py,compare_controls.py}

**SOURCE.** PRECHECK-SEAL.log records the prediction/fixture seal before execution. Its first line is a UTC clock value; the original checksum invocation in RUN.log ignored that non-hash line with a warning but verified both entries. The later strict replay explicitly skips it:

    tail -n +2 delivery/PRECHECK-SEAL.log | sha256sum --strict -c -

**SOURCE.** Actual serialized command from scratch above the delivery directory:

    (cd delivery; ulimit -Sv 1048576; timeout 20s python3 -I -B check_literals.py FIXTURES.json > LITERALS.json)

Memory ceiling is 1,048,576 KiB virtual address space (1 GiB); no budget reached. The checker limits the fixture file to 131072 bytes, materializes at most 160 live fixtures, accepts at most 8192 bytes per fixture and at most four edits. Negative controls are tiny offline data. The aggregate and per-case source relation, SHA-256 of reconstructed bytes, first decision, expected and observed results are in LITERALS.json. The two file digests are not the body digests. To replay without writing into the sealed folder, set stdout to a new path and compare with the sealed LITERALS.json.

**INFERENCE.** FIXTURES.json stores a single canonical hex baseline (including LF), the captured stdout/stderr synthetic bytes separately, exact raw token spellings, and byte recipes. A two-field edit is [unique old hex, replacement hex]; a four-field edit is [old hex, replacement prefix hex, number of ASCII spaces, replacement suffix hex]. Apply each edit to the prior exact byte string. The count flag patch changes neither bytes nor their digest. Reported integer stdout counts are printed as decimal strings so that a reader using a double-based JSON number parser need not round them. No import of comparison source, no real mapping, no process launch, no historical measurement, no native compiler and no installation.
