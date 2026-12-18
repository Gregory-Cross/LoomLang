# OCaml compiler build bootstrap

This milestone piece builds a trivial greeting module and a standard-library
test runner. It does not implement the evaluator or read Loom programs.

OCaml 5.5.2 is the existing private installation at
`C:\LoomBuild\toolchains\ocaml-check-20261117-1500`. No package manager or
download is needed. Run these commands with the installed Python:

```powershell
C:\Python314\python.exe -B C:\LoomLang\compiler\build.py build --kind clean --directory C:\LoomBuild\codex\loom-compiler\b01
C:\Python314\python.exe -B C:\LoomLang\compiler\build.py build --kind rebuild --directory C:\LoomBuild\codex\loom-compiler\b01
C:\Python314\python.exe -B C:\LoomLang\compiler\build.py test --directory C:\LoomBuild\codex\loom-compiler\b01 --suite pass.tests
C:\Python314\python.exe -B C:\LoomLang\compiler\build.py test --directory C:\LoomBuild\codex\loom-compiler\b01 --suite intentional-failure.tests
C:\Python314\python.exe -B C:\LoomLang\compiler\build.py test --directory C:\LoomBuild\codex\loom-compiler\b01 --suite empty.tests
```

The clean command requires a new directory, an immediate child of the build
root. Use another name if `b01` already exists; no deletion is performed.
Rebuild compiles the same ordered set again in that directory. All copied
sources, compiler products, private home/cache/temp folders and logs go there.
The sources under `compiler/src` are never compiled in place.

The command invokes `ocamlopt.exe` by absolute path. Its children receive the
successful contained check's explicit private environment, with writable home,
cache and temporary directories relocated into the build directory. The private
PATH is the exact successful check's value. The command does not mutate its own,
the user's or the system's environment. Tools invoked inside OCaml may use that
private search path, as in the contained check.

Each build holds the shared build slot and run slot, in that order. Each test
run holds the run slot. A busy slot refuses immediately; owned slots are
released in reverse order on success or failure. An unreadable acquisition
response also triggers a holder-checked cleanup attempt; an unconfirmed release
is reported as an error. Forced termination can still require coordinator
recovery of a stale slot. Tokens stay in memory. The
JSON logs record commands, source hashes, exit codes, output, times, slot events
and sampled physical-memory and commit-headroom minima. The ordered module set
uses one compiler driver at a time.

Test manifests are UTF-8 plain text with three tab-separated fields per row:
test name, input fixture file name, expected fixture file name. Blank lines and
`#` comments are ignored. Fixture bytes and expected results are independent of
the OCaml code. The runner reports names and selected/passed/failed counts.
`pass.tests` must exit 0; `intentional-failure.tests` must name one failed test
and exit 1; `empty.tests` must report zero selected and exit 2. Those latter two
non-zero outcomes are expected verification controls, not a green test suite.

**Named limit G3.** For a missing source file, the driver comparator checks only that the diagnostic contains nonempty text including the path. It leaves the exact OS wording and the failed operation unchecked.

Limit (M4): after an unconfirmed slot release, compiler/driver_build.py reports the body's exit status, not an infrastructure failure. A fix exists outside the repository, not yet reviewed (Codex F, card 0459, Part B). It lands with the next change to milestone B's pins.

Limit (M5): on Windows the six milestone B probes can announce PROCESSED after their answer file write failed (reproduced under a byte-range lock; card 0459, evidence/pass1/probes.json). The runners then compare the answer file with the selected names and fail the run, with the wrong cause. The fix is in the same Part B.

## M2 C source scan

A translation unit is one C file with its active includes and macros expanded.
With the shared build slot held through `slot.py`, give
`compiler/m2/development/c_forms.py` the trusted C and header files from one
`a1_bundle.py` output directory at a time. Repeat for the other mode. The
caller releases the slot even on failure. The scanner uses the pinned GCC
preprocessor and pycparser 3.12. Assembly inspection remains decisive.
A preprocessing failure or unavailable parser gives `unparsed` and exit 1.

On the build host, pip installed the pure Python `py3-none-any` distribution
in `C:\Users\grego\AppData\Roaming\Python\Python314\site-packages\pycparser`. The original
wheel source is unrecorded. To check the installation, use the same Python
interpreter and set `dist = importlib.metadata.distribution("pycparser")`. Require
version `3.12` and compare the imported package path with
`dist.locate_file("pycparser")`.
For every Python source in `dist.files`, compute SHA-256 over the bytes
at `entry.locate()` and encode the digest as URL-safe Base64 without trailing
`=`. Require `entry.hash.mode == "sha256"` and equality with
`entry.hash.value` from `RECORD`. This checks consistency with local
metadata. It cannot establish the wheel's origin.
