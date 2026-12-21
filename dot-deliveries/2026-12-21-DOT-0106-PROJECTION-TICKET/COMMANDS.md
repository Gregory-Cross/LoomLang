# DOT-0106 execution record

Only public pinned files were read for the technical work. The Git operations below downloaded public git objects into a separate cloud scratch clone without a checkout, and exported exactly four allowlisted blobs by hash-bound path. The repository was never executed, imported, modified, committed to or pushed by the author helper.

From an empty scratch working directory, the source read was:

```sh
git -c core.hooksPath=/dev/null clone --quiet --no-checkout --filter=blob:none https://github.com/Gregory-Cross/LoomLang.git public-pin
pin=928720a550f0a51cc93b88a417163b16562f5a94
git -C public-pin rev-parse --verify "${pin}^{commit}"
mkdir -p source/compiler/m2/{machine,runtime}
for f in compiler/m2/OPEN-ITEM.md compiler/m2/machine/a1_emit.py compiler/m2/runtime/a1_runtime.c compiler/m2/runtime/a1.h; do
    git -C public-pin cat-file blob "$pin:$f" > "source/$f"
done
```

Git 2.56.1. Pin read returned the full expected commit. Raw source SHA-256 verification completed 2026-12-21T19:08:48Z; actual byte counts and hashes are also logged by the audit. The audit verifies raw bytes before reading source lines. No checkout, filters, postimages or branch were used by the author helper.

From this delivery directory the exact test commands were run in the order below, serially:

```sh
tail -2 PREDICTIONS-SEALED.txt | sha256sum --check --strict -
prlimit --as=1073741824:1073741824 -- timeout 30s python3 -IB check_tickets.py --out TICKETS.json
prlimit --as=1073741824:1073741824 -- timeout 30s python3 -IB audit_ledger.py --pinned-source ../source --ledger TICKETS.json
```

Python 3.12.16, standard library only; `prlimit` util-linux 2.41.5, timeout GNU coreutils 9.7. The author checker requires shell and kernel address-space soft/hard limits of at most 1 GiB, caps fixture bytes at 128 KiB per input, allows at most 34 case definitions and 16 steps per trace, and enumerates only those listed. The audit bounds each pinned source by its listed byte length, the ledger by 2 MiB and at most 52 checked traces, 16 steps each and 1,024 snapshots. Shell timeout is 30 seconds per Python command; exit 124 is CAPPED. No cap was reached. No parallel tests or native runs.

The original 19:12:10 UTC check, before adding explicit projector-preservation metadata to each projected ledger edge, passed with the same counts as the 19:13:03 UTC final check. Fixture and expected bytes did not change; the text audit and state-delta audit are post-run integrity checks, not a new preregistered oracle or an independent review. The checkout and the source export are not part of the delivery.
