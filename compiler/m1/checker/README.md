# Independent M1 form checker

A form is a finite sequence of instructions for each reached definition. An origin identifies a source occurrence. A receipt binds the exact input bytes and reports which checks succeeded. This command checks the private M1 R1 form before the C printer runs.

From the repository root, choose fresh build and test directories below `C:\LoomBuild\codex`. The builder uses the installed OCaml compiler and the shared build slot. The test runner acquires both build and run slots. Both use the compiler bootstrap's private process environment.

~~~powershell
python -B C:\Users\grego\mods\memcap\run_capped.py --mb 1024 compiler\m1\checker\build_checker.py --directory $build
& "$build\m1-check.exe" --expect $expect --case P01 --piece1 $piece1Case --runtime compiler\m1\runtime\INTERFACE.md --form $form --receipt $newReceipt
python -B C:\Users\grego\mods\memcap\run_capped.py --mb 1024 compiler\m1\checker\test_checker.py --exe "$build\m1-check.exe" --expect $expect --interfaces $piece1Interfaces --runtime compiler\m1\runtime\INTERFACE.md --out $testDirectory --lowerer $lowererPackage
~~~

Supply the independently selected piece-0 `EXPECTED.json`, the case's completed piece 1 directory, the piece 4 runtime interface and the exact candidate form file. The normal form directory contains the lowerer's `receipt.json` and `declarations.json`. Pass `--lowering DIR` when these live elsewhere. The checker reads `INDEX.json` from the parent of the piece 1 case directory. G2 also reads `m1_runtime.h` beside the runtime interface, or the file supplied by `--runtime-header FILE`. The receipt destination must be new. The test runner's interfaces directory contains the five case directories. All indices are private to this edition.

W parses the canonical form bytes and checks block scope, temporaries, origin use, call operands, ownership and exits. G1 consumes each submitted instruction while walking the resolved integer graph in source order. G2 checks the separately bound declarations, observer labels and empty inventories. It compares the lowering receipt and declaration bytes to the form and the independently checked graph, manifests, labels and runtime. The scope contains the allowed table, the form's declared C entries and their exact prototype digests, the abstract permission categories and the manifest entries. The emitter checks status exits and ownership against its own generated C at the subsequent gates.

Exit 0 writes a structural clearance. Before printing, require the bindings for the lowering receipt, declarations, piece 1 index and runtime header, as well as the form, graph, labels, manifests, bound and runtime interface. Use those exact bytes and the checked `scope.declared_runtime_entries`. Each declared signature includes the return and parameter declarations through the terminating semicolon, with the header's internal line endings preserved. Exit 1 writes a form refusal with its first failed invariant and available coordinates. Exit 2 signals invalid intake or an I/O fault. Exit 3 signals host capacity exhaustion. A failed or incomplete invocation withholds printing. The checker produces no C and runs no subject.

On a refusal, `where` uses zero-based block, source-site and instruction indices. A call's `argument` is one-based. A malformed row preserves individually decoded coordinates. A call operand fault uses the consuming call and its child position. A source-walk discrepancy uses the required source occurrence and, for a child, its qualified `caller_site`. A return has its own `exit` field. A missing instruction uses the next required position. A foreign origin has separately qualified coordinates. A whole-document binding failure can have an empty location. Lowering declaration failures identify the affected field. An entry mismatch also gives the zero-based declaration row where present, its symbol and any identified source use. A missing entry identifies the required symbol.

The builder checks the published runtime interface and the nine runtime C source and header files against piece 4 R1 before compiling. The executable records that edition's patch digest under `inputs.required_runtime_patch`. Downstream build and image evidence must bind the actual runtime they use.

Pass `--lowerer $lowererPackage` to the test runner to exercise all five production forms and both controls directly from their sealed indexes. The declaration tests exercise production intake, including a rebound faulty signature. Pass `--witness DIR` to use the integrated review's exact good and planted files. The separate gate probe exercises defensive branches below validated intake. On this host use fresh scratch directories and the runner's build and run slots for native checks.

~~~powershell
python -B C:\Users\grego\mods\memcap\run_capped.py --mb 1024 compiler\m1\checker\tests\test_scoped_gates.py --interfaces $piece1Interfaces --forms $testDirectory --runtime compiler\m1\runtime\INTERFACE.md --out $probeDirectory
python -B C:\Users\grego\mods\memcap\run_capped.py --mb 1024 compiler\m1\checker\tests\test_lowering_declarations.py --exe "$build\m1-check.exe" --expect $expect --interfaces $piece1Interfaces --runtime compiler\m1\runtime\INTERFACE.md --lowerer $lowererPackage --out $declarationTests
~~~
