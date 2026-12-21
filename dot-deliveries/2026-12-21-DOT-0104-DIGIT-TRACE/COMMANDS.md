# SOURCE: author commands

The public pin and all five exact source paths are listed in INPUT_BINDINGS.json. In separate cloud scratch, setup created an empty Git object store, set its origin to the public LoomLang repository and fetched the named commit with no checkout. For each allowlisted public path, created just its input directory and wrote the pinned blob bytes. In the commands below, paths are relative to the card scratch.

    git -C gitread init -q
    git -C gitread remote add origin https://github.com/Gregory-Cross/LoomLang.git
    git -C gitread config remote.origin.promisor true
    git -C gitread config remote.origin.partialclonefilter blob:none
    pin=928720a550f0a51cc93b88a417163b16562f5a94
    git -C gitread fetch --no-tags --depth=1 --filter=blob:none origin "$pin"
    test "$(git -C gitread rev-parse FETCH_HEAD)" = "$pin"
    for p in compiler/m2/OPEN-ITEM.md compiler/m2/runtime/a1_nat.c compiler/m2/runtime/a1_nat.h compiler/m2/development/a1_differential.c compiler/m2/development/a1_differential.py; do
      mkdir -p "inputs/${p%/*}"
      git -C gitread show "$pin:$p" > "inputs/$p"
    done
    sha256sum inputs/compiler/m2/OPEN-ITEM.md inputs/compiler/m2/runtime/a1_nat.c inputs/compiler/m2/runtime/a1_nat.h inputs/compiler/m2/development/a1_differential.c inputs/compiler/m2/development/a1_differential.py

CHECKOUT.log records the observed source hashes, versions and UTC. No inputs outside that list were read for technical work. No repository code was executed. The finite checker compares seals before any modeling and makes no network or subprocess calls.

    (ulimit -Sv 1048576; timeout 30s python3 -I -B delivery/check_digits.py --inputs inputs --fixtures delivery/FIXTURES.json --write delivery/DIGITS.json)
    (ulimit -Sv 1048576; timeout 30s python3 -I -B delivery/check_digits.py --inputs inputs --fixtures delivery/FIXTURES.json --verify delivery/DIGITS.json)

Use the second command for read-only replay. The first requires that DIGITS.json not already exist. Bounds: 1,458 baseline labels plus four single-plant overlays, 200 callbacks per trace, 3 at-most-200-read synthetic controls, 1 MiB per pinned input, 8 KiB for FIXTURES.json and 100,000 bytes of compact output. JSON numeric input values larger than the safe integer width of some readers are decimal strings; limb words are ordinary unsigned JSON integers. No reference runner, random generator, compiler or native fixture used. The initial wrong selected decimal was corrected with Python str(2**96) only; the still-failing original fixture and path-redacted original diagnostic are retained separately.
