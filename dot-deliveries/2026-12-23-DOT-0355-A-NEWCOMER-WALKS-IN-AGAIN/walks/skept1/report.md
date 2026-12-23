# Simulated newcomer: sceptic
I seek a demonstrated result, not a claim of proof. I opened README.md, LINUX-QUICKSTART.md, SHEET.md, QUICK-ERRORS.md in that order. First impressions: README explicitly says "Nothing is proved in Loom" and partial acceptance, but the Linux link followed by Windows "no verified fresh-install route" briefly makes the two routes sound contradictory. I chose Linux teaching route. The first README fragment is not runnable; the Linux quickstart's first fixture is B2/T03, not the two-work-grant example on README. Quick errors offers an invocation but its healthy example is not attached; the Sheet supplies a complete alternative.

Start time 08:59:20 UTC (tool output). Versions observed: git 2.56.1, OCaml 4.14.1, GCC Debian 14.2.0-19, Python 3.12.16.
## Commands and elapsed times
- 08:59:20–08:59:35 (~15s): version checks, copied linked linux-quickstart.py, `git clone https://github.com/Gregory-Cross/LoomLang LoomLang`.
- 08:59:35–38 (3s): `git -C LoomLang checkout --detach 3240bc189346a71dad3962dae1191fb6033a4ff8`; `flock ../loom-workshop-r5/build.lock python3 linux-quickstart.py LoomLang loom-linux build` built evaluator. build.log retained.
- 08:59:41 (<1s): `flock ../loom-workshop-r5/build.lock python3 linux-quickstart.py LoomLang loom-linux one` returned 5, empty public actions/later readable state. one.log retained.
- Opened EDITION.md (first 100 lines), reference/ocaml/README.md, its PROGRAM-INPUT.md and consulted headings for GRAPH-INPUT.md. The runner just says B2/T03; no linked exact B2 start path found by search. Chose the first *editable* complete example directly on SHEET.md rather than the opaque fixture from quickstart.
- 08:59:41–57 (~16s simulated): extracted Sheet's one-line JSON; wrote changed, own-add, refusal; saved predictions.md before launch. Used launch command from QUICK-ERRORS, matching actual keys and count, with exact commands in custom.log. `flock ../loom-workshop-r5/build.lock python3 custom-run.py > custom.log` at 08:59:57, all eight purchases in <1s. Script enforces 1GiB AS / 8MB file / 12s caps. All exit 0, empty stderr.
- 09:00:02–06 (4s): `flock ../loom-workshop-r5/build.lock python3 linux-quickstart.py LoomLang loom-linux suites`; 13 PASS lines, 904 observer runs.

## Outcomes
SheetLocal result 0, linked-exact debit 1/0, availability 0/0; ChangedSheet result 5, same sample. OwnAdd predicted 32 total work /3 construction including entry and reads; observed 5, 29/3 selected debit, 8/2 available; benign construction shortage predicted zero add debit, availability 37/2, deficit 1. Observed both projections report construction stop, linked exact 37/2 available and 0/0 debit, private record construction check deficits 0/1 and released hold 29/0. All predictions matched. Four self-contained input files and full output logs retained.

## Proof in three sentences
I reproduced the reference evaluator on Linux and checked 904 regular fixture runs against their recorded byte lengths and digests, then matched my own hand predictions on four documents under each observer. That is finite implementation/conformance evidence, not a proof that the proposed E3 rules are sound or that all compiler outputs preserve those rules, and it does not establish the reported Windows installation. The advertised representation discovery and theorem machinery are goals: the README says explicitly that nothing is proved in Loom and that the two main theorems are still owed.

## Friction and recommendations
1. README's non-runnable example, Linux quickstart's opaque B2/T03, Sheet's full example, and QUICK-ERRORS's missing newcomer-00 sample are four entry points. Link directly to an editable JSON file and give exact launch command against loom-linux/evaluator for that same file immediately after quickstart one. Then say to change pool.v0 or grant.W, with expected result.
2. First visible custom evaluator output is lengthy private-event JSONL (not just abbreviated projection). Show a short exact way to extract the last line; define ordinary versus linked-exact and demonstrate W/C on a concrete example. 
3. The Windows section's "no verified fresh-install route" should say no verified *Windows* fresh-install route. Existing Linux route succeeded on this one environment; that isn't a second distribution.
4. EDITION and SHEET say bind exact descriptor independently, Edition says receipt binds actual bytes, but neither explains how a newcomer actually verifies descriptor digest in this teaching route. The supplied label K0/H0 works; do not confuse those labels with genuine bindings.

No blocking stop or hint needed; no proof verification or native compiler run attempted. This is an AI-simulated newcomer, not human participant evidence.
