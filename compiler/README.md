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

**Named limit G3.** For a missing source file, the driver comparator checks that `operation` is `open` and that `system_error` is nonblank and contains the path. It does not check the exact OS wording.

**Driver status (M4).** When a build or check returns, `driver_build.py` records `body_exit_code`. It uses that result as the command exit code only after the slot context exits normally. An ordinary release exception leaves the command exit code at 2. Check the journal for each release outcome.

**Probe output (M5).** The six milestone B probes report `PROCESSED` only after the answer writer flushes and closes the output file successfully. A handled output error gives exit 2 without that marker. Check the process exit, count and answer bytes together. A complete file can still accompany a close error.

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

## M2 C text beside a second writer

`compiler/m2/machine/LAYOUT.md` says how a compiled program of edition 3 or 4
is laid out, rule by rule. `compiler/m2/development/layout_writer.py` writes
the C text a second time from those rules. After a change of the emitter in
`compiler/m2/machine`, of a set or of the shelf, run

```powershell
C:\Python314\python.exe -B C:\LoomLang\compiler\m2\development\layout_writer_test.py
C:\Python314\python.exe -B C:\LoomLang\compiler\m2\development\layout_writer_test.py --faults
```

The first takes some seconds and must end with `0 wrong`. The second plants
slips in the emitter, in memory, and takes about a minute. Neither builds an
image. A difference means "look": either side can be right. Whoever changes the
text on purpose changes the rule in `LAYOUT.md`, then the writer, then the
emitter, and never copies lines of the emitter into the writer.
