# 0302 — A workshop on Dot's Linux machine

**PARTIAL — functioning Linux workshop verified.** OCaml 4.14.1, GMP 6.3.0 and Zarith 1.13 are installed in a local workspace prefix; exact large-integer smoke passed. The pinned Loom regular evaluator builds. All 13 reference suites (904 runs) reproduced the exact published record lengths and SHA-256s, with no diagnostic, incomplete run or abnormal exit. All 400 E3 prediction runs agree after explicitly correcting 68 author-comparator display-encoding mistakes. The public E3 G28 program was actually emitted as C, compiled by GCC and run; its 8,715 record bytes match the Linux evaluator byte for byte. **Missing:** the earlier 0281 and 0282 exact start/prediction banks are not sealed by this card, so their 1,315 documents were NOT RUN. Original historical expected record files are not supplied, so their comparison is hash-and-length, not direct byte comparison. The composite clean-workshop command combines individually tested stages but was not rerun in its entirety, nor was an intentional cloud restart performed after installation. No installed or accepted Windows image, native Windows result, or independent review is claimed.

## 1. Bindings and environment
SOURCE: all 11 card-listed inputs were retrieved from the immutable public Git commits in INPUT_BINDINGS.json and SHA-256 checked before use. The necessary evaluator and compiler dependencies were taken only from the exact public base 9485e685588adab3aa95dece386ba0d9df7aff95; the pinned runner's regular source locks and checks.json fixture hashes were matched. See evaluator/DEPENDENCIES.json and compiler/source-sha256.txt. Additional necessary dependencies without a separate published SHA are recorded with actual SHA and pinned commit, rather than represented as independently sealed card inputs. No unrelated private evidence.

SOURCE: Linux x86_64, glibc 2.41, GCC 14.2, Python 3.12.16, Git 2.56.1. Nine visible CPUs, approximately 9.7 GiB machine RAM and a 20 GB workspace filesystem; final free bytes 17,225,723,904 at tool installation/check stage. Not a dedicated per-job guarantee. All child builds/checks sequential under 1 GiB virtual address caps and finite time bounds. No settings, paid service, credentials or owner PC changes.

SOURCE: TOOLS.md, tools.sha256 and BUILD-LOGS.txt. OCaml configured and built successfully from source. GMP's normal and portable configurations both first refused missing m4; GNU m4 1.4.19 itself built from the official GNU release, then GMP portable C (--disable-assembly) built successfully; Zarith configured, built and installed against that prefix. Zarith's version is confirmed by Z.version and a real exact result 340282366920938463463374607431768211473 (= 2^128+17), linked to prefix libgmp.so.10. Initial smoke command used an incorrect nested library path; corrected without changing any arithmetic. No system package manager root permission required. Exact public source archives and installation remain in lasting workspace. No restart performed solely for this card while work was running. Fresh process invocation of the installed compiler, library and evaluator verified; earlier scratch survived a prior suspension, but post-install restart survival is not yet directly observed.

## 2. Reference evaluator and checks
SOURCE: evaluator/EVALUATOR.md, SUITES.log, CHECKS.log and the R2 comparison. Build uses staged regular sources (all 18 matched bound regular hashes), pinned runner's original source preparation and module order plus a two-function compatibility shim, List.find_index and List.filter_mapi, for OCaml 4.14.1. Not a modification to repository files. The ELF binary is not compared as a Windows PE identity.

SOURCE: 904 suite runs across 13 original suite plans, totaling 6,786,095 canonical bytes. All 13 aggregated lengths and SHA-256s match the runner's reference identities, and stderr is empty. No anomalies, no time or size cap reached. The exact original expected byte files are not part of the named input; cryptographic identity supports equality but is not an executed direct memcmp against those files.

SOURCE: 180 hash-identified E3 examples plus 20 named derived starts, both ordinary and linked-exact observers, 400 runs total. The first frozen wrapper reported 68 mismatches (34 starts x 2 observers), solely because compound mathematical values in checks.json use arrays while the reference records use the documented text renderer. The separately frozen R2 comparison preserves all actual bytes and every original mismatch, converting only expected compound values according to the pinned case/tuple rendering rules. It also adds the 40 derived final-row/stop-axis checks. No corrected difference on the stated compared fields. This is an author harness mistake, not an evaluator fault. See evaluator's complete discrepancy list; no tuning of starts or actual records. Any field not specified by the prediction is not certified by the prediction. In particular this is not an exhaustive language correctness result.

## 3. Actual compiler and G28
SOURCE: compiler/RESULTS.md. Repository's own production-mode emitter printed pinned G28, compiled by GCC under thin POSIX parent/child transport stand-ins, no repository source edits. Manifest flags sizing_only, not final image qualification. Compiler child and independently built Linux evaluator both run 618 unchanged bytes, exactly equal stdout: five records, 8,715 bytes, SHA-256 3b2d954b56fe883e5561fb46c61350623285b01ee3a7a74198f557395b79a3f1, ending return a.0(a.1(2)), 4 paid events, W=9 C=4. Direct cmp on actual output. Folder runner also reproduces both G28 observer captures. A second fresh compiler replay reproduced source, image and stdout. This is a healthy Linux smoke, not a production Windows release or proof for all starts.

## 4. Commands and timing
PROPOSED reproducible composite from an empty folder (public bare clone with base already fetched):
```sh
bash workshop.sh PUBLIC_BARE_REPO NEW_EMPTY_WORKSHOP
```
For an explicit public/owner-authorized folder of single JSON start documents:
```sh
bash run-folder.sh WORKSHOP PUBLIC_START_FOLDER NEW_RESULTS_DIR
```
The second command gives ending/result/W/C/paid-event count/canonical record SHA with raw stdout saved. See README.md for the direct equivalent and scope. Actual source-install, evaluator stages and empty compiler replay were executed separately; the composite all-in-one was assembled after the staged runs, syntax-checked and not executed again as a single fresh run.

| Step | Wall seconds | max RSS KiB (largest reported child) |
|---|---:|---:|
| OCaml configure / make / install | 7.091 / 264.856 / 2.422 | 218,556 |
| GNU m4 configure / make / install | 27.754 / 13.438 / 0.530 | 82,236 |
| GMP configure / make / install | 11.679 / 65.987 / 0.335 | 35,920 |
| Zarith configure / make / install | 0.163 / 1.970 / 0.055 | 60,188 |
| Zarith smoke compile / run | 0.100 / 0.002 | 19,840 |
| Loom regular evaluator build | 2.012 | 100,900 |
| 904 suite runs | 5.060 | 28,800 |
| 400 E3 prediction runs | 3.101 | 47,540 |
| G28 compiler printing / GCC / native execution | 0.114 / 2.123 / 0.065 | 44,588 |
| G28 Linux evaluator | 0.008 | 8,832 |

These are bounded measured subprocess invocations, not total concurrent physical-memory measurements. See original per-lane timings and raw-log hashes. Prefix occupied approximately 491 MiB after installation. No limit reached by successful run. Full raw package build logs remain in the workspace; compact public log extracts with raw SHA/size and diagnostic/timing records are delivered.

## 5. Missing old panel and Lean
SOURCE: 0281 and 0282 REPORT.md are the only old delivery files sealed by the card. Their reports state counts, but do not contain the byte-exact start banks and prediction files. Their complete 1,215 + 100 start comparison is NOT RUN, not zero differences. Asked owner to relay exact paths, immutable commits and SHA-256s to coordinator. The current 68 display discrepancies are not that comparison; they all carried over unchanged in original captures and were corrected at the wrapper only. No silence of pages or possible evaluator fault was established by this finite E3 comparison. Once the earlier banks are separately bound, the folder workflow can produce the requested comparison.

SOURCE/INFERENCE: LEAN.md. Official installer endpoint responds, platform and Git/curl dependencies are supported; should be feasible via workspace-local ELAN_HOME without changing shell startup. Example official compressed Lean 4.18.0 Linux asset is 333,619,526 bytes; exact installed footprint and disk left after installation are NOT RUN. Approximately 17 GB remained after current workshop; no Lean installation requested by 0302.

**Conclusion.** The workstation is now useful for genuine small Linux evaluator and compiler tests before external review. A later card must still bind the test data, distinguish normal exits, refusal, timeout and invalid host conditions, and retain the unaltered observed records. Reuse the Linux workshop, not a claim of installation or acceptance on the owner's machine.
