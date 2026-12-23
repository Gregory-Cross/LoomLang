# Official second OCaml toolchain
SOURCE (accessed 2026-12-23 UTC): https://opam.ocaml.org/packages/ocaml-base-compiler/ocaml-base-compiler.5.2.1/opam metadata bytes SHA-256 bb60c93ca90bfb7709ceab2e3c5ebbfba0aee7cc51efb1cc4b3155ae98880315; its `url` field names the OCaml project's official release at https://github.com/ocaml/ocaml/releases/download/5.2.1/ocaml-5.2.1.tar.gz and SHA-256 2d0f8090951a97a2c0e5b8a11e90096c0e1791d2e471e4a67f87e3b974044cd0. Actual archive hash matched; archive member paths preflight passed (4,731 members); extracted under scratch only, with the safe data filter.
PROPOSED trial commands (with SCRATCH a new local directory):
```sh
./configure --prefix="$SCRATCH/prefix" --disable-debug-runtime --disable-ocamldoc --disable-ocamltest --disable-ocamldebug
make -j1 world.opt
make -j1 install
```
Configure and Makefile target paths were inspected from the verified upstream release; no remote build scripts, keys or sign-ins. No system install or settings change; build and target prefix both inside scratch. Serial system/GCC build, combined timeout 600s and address space 1 GiB, file limit 4 GiB; no Zarith needed for these reference sources. The package acquisition is a toolchain dependency under the public card's authorized Linux-tool rule, not a new Loom source input.
The first build session was intentionally interrupted (exit 130, configure completed, partial compiler objects retained) to release the shared slot for earlier cards. No toolchain result was claimed from that interrupted attempt. The next command resumes the same source/prefix rather than weakening a test.

SOURCE: resumed `make -j1 world.opt && make -j1 install` under 525 s cap succeeded in 3m40.348s, exit 0. Actual new compiler reported 5.2.1. The script build, example and all 13 suites then passed; see second-actual.log. The two versions are on the same Debian host; this is not a full fresh-machine trial.
