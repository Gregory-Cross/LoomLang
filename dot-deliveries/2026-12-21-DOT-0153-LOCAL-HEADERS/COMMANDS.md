# Reproduction commands and limits

Commands below are serial and run in the card's separate cloud scratch. Names are relative to that scratch or the delivery folder. Observed tool versions: Git 2.56.1 and Python 3.12.16; the checker ran on Linux x86_64. All clocks in the logs come from `date -u +'%Y-%m-%dT%H:%M:%SZ'`.

Public input copy and verification: clone without checkout to `public/` with `git clone --quiet --no-checkout --filter=blob:none https://github.com/Gregory-Cross/LoomLang.git public`. With `pin=928720a550f0a51cc93b88a417163b16562f5a94`, verify `git -C public rev-parse "$pin^{commit}"`. For each listed repository path `$path`, create its parent under `inputs/`, run `git -C public cat-file blob "$pin:$path" > "inputs/$path"`, measure `sha256sum "inputs/$path" | cut -d' ' -f1` and compare to the named digest. No other blobs are used in technical work. The resulting public-only measurements are in `PUBLIC-INPUTS.log`.

From the delivery folder, record `date -u +'%Y-%m-%dT%H:%M:%SZ'` and `sha256sum PREDICTIONS.md` before the first checker execution. Set the 1-GiB virtual-address-space ceiling before starting each Python command:

    ulimit -v 1048576
    python3 --version
    uname -s -m
    ulimit -Sv
    ulimit -Hv
    time -p timeout 120s python3 -I -B check_headers.py --fixtures FIXTURES.json --output HEADERS.json

After the checker terminates, as a separate serial command:

    ulimit -v 1048576
    timeout 120s python3 -I -B audit_readout.py ../inputs

The readout needs only the two listed public TSVs at their repository-relative paths under `../inputs`. It reads their rows as inert text; it does not evaluate, treat field strings as paths, or invoke existing fixture code. The checker needs only FIXTURES.json. Neither program imports anything beyond Python's standard library. The checker tests the 114,000-label, 64-byte and ten-child upper bounds and logs a reached cap as CAPPED. The readout limits each TSV to 128 KiB and its result document to 512 KiB. Preserve all duplicate labels. RUN.log and AUDIT.log give the measured time, counts and status.
