# E3 ordinary Linux compiler smoke lane

SOURCE: exact pinned public base 9485e685588adab3aa95dece386ba0d9df7aff95. The script extracts the 28 paths listed in source-sha256.txt, checks each digest, and uses machine/a1_bundle.py without altering it. G28 is named in the card-bound E3 checks.json table and its hash in that table matches its bytes.

## Reproduce
```sh
bash replay.sh PUBLIC_BARE_REPO EMPTY_NEW_SCRATCH_DIR BUILD_LOCK CHECK_LOCK
```
The two lock files are shared with other jobs, existing writable parent directories required. Use the same lock for all concurrent native builds, and a shared check lock for all bounded runs. The script expects Linux GCC and Python 3.12+ available; no OCaml, network, installed evaluator, Windows launcher or repository writes are needed. It executes one compile and run, with 1,073,741,824-byte per-process address-space cap, mutually exclusive native build, 90s compiler process timeout and 15s child process timeout. Metrics are wall time and the operating system's maximum child-process RSS recorded by Python resource.getrusage, not aggregate physical-memory consumption of a process tree.

SOURCE: the print command is repository a1_bundle.py with production mode and no plants/frames. Its own manifest records sizing_only=true: this is a source bundle, not final verified Windows image. No invented frame measurements. The original machine/a1_emit.py prepare produces the ordinary offer from unchanged G28 bytes. The generated child reads the exact offer frame and sends readiness through a real inherited POSIX pipe; no live named-pipe channel requested. Its stdout is captured unchanged. No Windows stack, launcher, live-channel monitoring, image receipt, release or installation claim.

## Linux stand-ins
PROPOSED: two small headers are separate from pinned source files and generated units. windows.h maps DWORD, BOOL and HANDLE (FD) types and GetEnvironmentVariableA, WriteFile and CloseHandle to the ordinary POSIX process equivalents. It deliberately refuses unsupported SetNamedPipeHandleState; this lane does not request LOOM_M2_LIVE. io.h maps _fileno, _get_osfhandle and _setmode binary flag checks to POSIX descriptors (already byte streams). run_child.py passes only locale and its own readiness pipe descriptor, captures unchanged stdout and stderr. No original or generated repository source changed after source bundle generation.

## Compare with evaluator
When a Linux-built evaluator is supplied, use its verified binary and unchanged source document (not the stripped child offer):
```sh
evaluator E3/G28 ordinary program-stdin 618 < compiler/m2/editions/E3/mixed/G28.json > evaluator.jsonl
python -B compare_records.py native.jsonl evaluator.jsonl
```
Execute this under the shared check lock and memory/time bounds. Exact bytes, length, digest, final LF, line counts and all field differences of corresponding JSON lines are reported; no normalization grants a pass. Compare separately to the frozen predictions (FREEZE.md).
