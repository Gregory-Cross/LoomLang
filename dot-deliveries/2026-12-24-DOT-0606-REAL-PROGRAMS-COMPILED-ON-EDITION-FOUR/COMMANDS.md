## Reproduction on Linux by Dot (not installed/pinned Windows build)

Verify every path in INPUT_BINDINGS.json shards against its named public
commit or bound earlier delivery SHA-256 and byte count. Copy only named
compiler/, reference/ocaml/ and examples/ inputs into own scratch T.
Apply exact eight last-lines-four series/*.patch in order with
git apply --check then git apply --include='compiler/**'
--include='reference/ocaml/**' --include='examples/**', never Git
index/repository writes. Patch2 deliberately spaced test document emits
one whitespace warning. The scoped tree is enough for this experiment,
not whole repository installation. No unbound source read.

Use SHA-bound unchanged final-source reference cache (22/22 exact
source file bytes compared, REFERENCE-SOURCE-MATCH.tsv); regular Linux
OCaml4.14.1+Zarith executable matching previous bound 0595 reported
SHA72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8.
No fresh compiler pin or installed claim. Reader's independent fresh
page-only reference attempt found source-region-count mismatch.

Python3.12.16, gcc (Debian14.2.0-19). Use the provided own Linux-only
windows.h/io.h headers for direct healthy production-mode C byte-pipe
transport. No compiler runtime/source/emitted C edits or altered native
programs. Compile all seven actual a1_bundle units with gcc -std=c11
-O0 -fno-inline -fno-lto -Wall -Wextra -Werror -D_POSIX_C_SOURCE=200809L
-fstack-usage -I Linux-shim -I emitted-directory, then gcc unit objects
-o program. Runtime objects reused only for identical unit+header+flag+
shim hashes. Program input framing via exact a1_emit.prepare, child
ready pipe from own POSIX descriptor, optional live channel absent.
No Windows PE/gate/plan/physical frame verification was attempted.

Generate exact public starts (PLAN hash freeze):
python -B delivery/generate.py Q T T/starts
python -B delivery/runner.py Q T REF ID1 ID2 ...
The runner holds one shared flock with 180s alarm acquisition,
4GiB virtual memory per child, 60s child time,2GiB output bytes,
8MiB single-line,1MiB stderr. A pair is the one card-requested
comparison in one exclusive slot (two child processes). It compares
line-by-line bytes while streaming, bounded queues; never stores raw
records. Count-only sequential timing is separate:
python -B delivery/count-only.py Q T REF ID1 ID2 ...
Apart from the initial smoke, R2 fixed post-pipe-exit deadline
accounting; R3 distinguishes exact pre-entry reports. Original
source freeze hashes are retained under runner-r1.py and runner-r2.py.
Stop at cap; do not misrepresent missing reference as mismatch.
For frozen binary selection supplement:
python -B delivery/selection-replay.py Q T REF
Reader supplemental author start prepared from final patch5 example
15 and checked exact reader start digest before running:
python -B delivery/reader-supplement.py Q T REF

For compiler-only large measurements, use the supplied count-only
script with the chosen id and reference/compiled sides separately
where requested. All timings are child wall time excluding lock/build,
RSS via wait4, user/system CPU time. Pair timings can include
cross-stream backpressure; count-only times are independent.

R4 uses os.kill once on the individually launched own child, with
wait4 resource collection, because repeated Popen.kill can poll and
reap first. After an owned runner hung at a timeout, separately
frozen benign timeout-control.py showed both close-pipe/sleep
children cap correctly, exit−9 at0.221s. Retry exact input, not
source. Native-only large script:
python -B delivery/large-native-only.py Q T REF proth-200digit sieve-16384 sieve-65536
Use primary pair runner separately for frozen large paired starts;
paired65536 NOT RUN after the compiled-only 60s cap, per scope.
The runner compares all common complete lines; it does not certify
the final partial line of a cap-truncated stream, nor the rest of
a peer stream after incomplete termination. No prefix/full match
claim beyond completed compared lines and hashes actually observed.
Reconstruct both supplement starts before their replay:
python -B delivery/prepare-supplements.py Q T
This independently verifies original/new binary selection and reader
start SHA, then writes new scratch starts only.
