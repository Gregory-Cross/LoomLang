# Replay commands and bounds

SOURCE. A read-only PowerShell hash check of the owner-bound inputs occurred separately; only six public source bindings are reproduced here. No repository files were changed. Inputs are bound by exact blob bytes at 928720a550f0a51cc93b88a417163b16562f5a94.

A fresh scratch directory contained public clone, named blobs and this delivery; relative names below denote only those files. Tool versions and times: RUN.log. Fetch/materialize commands (one named path per cat-file call, no checkout or source execution):

    git init -q source
    git -C source remote add origin https://github.com/Gregory-Cross/LoomLang.git
    git -C source config remote.origin.promisor true
    git -C source config remote.origin.partialclonefilter blob:none
    git -C source -c credential.helper= fetch --depth=1 --filter=blob:none --no-tags origin 928720a550f0a51cc93b88a417163b16562f5a94
    git -C source rev-parse FETCH_HEAD
    git -C source -c credential.helper= cat-file blob 928720a550f0a51cc93b88a417163b16562f5a94:compiler/m2/OPEN-ITEM.md > inputs/compiler/m2/OPEN-ITEM.md
    git -C source -c credential.helper= cat-file blob 928720a550f0a51cc93b88a417163b16562f5a94:compiler/m2/a1_compare.py > inputs/compiler/m2/a1_compare.py
    git -C source -c credential.helper= cat-file blob 928720a550f0a51cc93b88a417163b16562f5a94:compiler/m2/machine/launcher.py > inputs/compiler/m2/machine/launcher.py
    git -C source -c credential.helper= cat-file blob 928720a550f0a51cc93b88a417163b16562f5a94:compiler/m2/development/a1_sparse.py > inputs/compiler/m2/development/a1_sparse.py
    git -C source -c credential.helper= cat-file blob 928720a550f0a51cc93b88a417163b16562f5a94:compiler/m2/compare.py > inputs/compiler/m2/compare.py
    git -C source -c credential.helper= cat-file blob 928720a550f0a51cc93b88a417163b16562f5a94:compiler/m2/machine/a1_emit.py > inputs/compiler/m2/machine/a1_emit.py
    sha256sum -c sha-check.txt

The sha-check file was formed directly from the six path/hash bindings. Reproduce from this delivery with no source imports:

    sha256sum PREDICTIONS.md check_stdin.py
    (ulimit -Sv 1048576; timeout 30s python3 -I -B check_stdin.py STDIN.json)

Limit: one serial checker process, 1 GiB virtual memory, 30 s wall deadline, exactly 48 + 12 fixtures, standard-library Python. A separate projection unit exercise checks the withheld wrapper, not a new launcher fixture. Logical JSON result <100,000 bytes. No checker cap reached. Preserve the original manifest for verification; when replaying, write STDIN.json to a copy, not this sealed packet.
